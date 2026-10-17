import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AssistantMessage } from "./AssistantMessage";
import type { ChatMessage } from "./client";

// Stage 7 (ADR-0089): assistant text is rendered as text, never as HTML.
describe("assistant text", () => {
  it("shows markup in an answer as literal text", () => {
    const message = {
      id: "m1",
      conversation_id: "c1",
      seq: 2,
      role: "assistant",
      kind: "help",
      text: '<img src=x onerror="alert(1)"> **bold** <script>alert(2)</script>',
      payload: { interpretation: { classification: "help" } },
      created_at: "2026-10-17T00:00:00Z",
    } as unknown as ChatMessage;
    const { container } = render(<AssistantMessage message={message} />);
    expect(container.querySelector("img")).toBeNull();
    expect(container.querySelector("script")).toBeNull();
    expect(screen.getByText(/onerror="alert\(1\)"/)).toBeInTheDocument();
  });
});
