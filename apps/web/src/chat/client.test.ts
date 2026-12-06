import { afterEach, describe, expect, it, vi } from "vitest";
import { parseSse, streamMessage } from "./client";
import { setAccessToken } from "../auth/session";

afterEach(() => {
  vi.unstubAllGlobals();
  localStorage.clear();
});

describe("parseSse", () => {
  it("parses complete blocks and keeps the unfinished remainder", () => {
    const text =
      'event: status\ndata: {"step": "plan"}\n\nevent: token\ndata: {"text": "The "}\n\nevent: tok';
    const { events, rest } = parseSse(text);
    expect(events).toEqual([
      { type: "status", data: { step: "plan" } },
      { type: "token", data: { text: "The " } },
    ]);
    expect(rest).toBe("event: tok");
  });

  it("drops malformed blocks and accepts CRLF", () => {
    const { events } = parseSse(
      'event: token\r\ndata: not json\r\n\r\nevent: message\r\ndata: {"kind":"answer"}\r\n\r\n',
    );
    expect(events).toEqual([{ type: "message", data: { kind: "answer" } }]);
  });
});

describe("streamMessage", () => {
  it("posts with the bearer and delivers events in order", async () => {
    setAccessToken("token-1");
    const body =
      'event: conversation\ndata: {"conversation_id": "c1", "user_message": {"id": "u1"}}\n\n' +
      'event: message\ndata: {"id": "m1", "kind": "answer"}\n\n';
    const fetch = vi.fn(async (_url: string, init?: RequestInit) => {
      expect((init?.headers as Record<string, string>).Authorization).toBe(
        "Bearer token-1",
      );
      expect((init?.headers as Record<string, string>).Accept).toBe(
        "text/event-stream",
      );
      expect(JSON.parse(String(init?.body))).toEqual({
        text: "hello",
        conversation_id: "c0",
      });
      return new Response(body, {
        status: 200,
        headers: { "Content-Type": "text/event-stream" },
      });
    });
    vi.stubGlobal("fetch", fetch);
    const seen: string[] = [];
    await streamMessage("hello", "c0", (event) => seen.push(event.type));
    expect(seen).toEqual(["conversation", "message"]);
  });

  it("throws the API error for a non-2xx answer", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response(
            JSON.stringify({
              error: {
                code: "llm_unavailable",
                message: "The assistant is temporarily unavailable.",
                details: [],
                correlation_id: "t-1",
              },
            }),
            { status: 503, headers: { "Content-Type": "application/json" } },
          ),
      ),
    );
    await expect(streamMessage("hello", null, () => {})).rejects.toMatchObject({
      status: 503,
      code: "llm_unavailable",
    });
  });
});
