import { Navigate, Route, Routes } from "react-router";
import { IngestionPage } from "../admin/IngestionPage";
import { UsagePage } from "../admin/UsagePage";
import { LoginPage } from "../auth/LoginPage";
import { RequireAdministrator, RequireAuth } from "../auth/RequireAuth";
import { ChatPage } from "../chat/ChatPage";
import { Dashboard } from "../dashboard/Dashboard";
import { ForecastDetailPage } from "../forecasts/ForecastDetailPage";
import { ForecastsPage } from "../forecasts/ForecastsPage";
import { JobDetailPage } from "../jobs/JobDetailPage";
import { JobsPage } from "../jobs/JobsPage";
import { MapPage } from "../explorer/MapPage";
import { ProfilesView } from "../explorer/ProfilesView";
import { DatasetGuard } from "./DatasetGuard";
import { Layout } from "./Layout";
import { Stub, STUBS } from "./Stub";

function Guarded({ children }: { children: React.ReactNode }) {
  return (
    <RequireAuth>
      <DatasetGuard />
      {children}
    </RequireAuth>
  );
}

function Admin({ children }: { children: React.ReactNode }) {
  return (
    <Guarded>
      <RequireAdministrator>{children}</RequireAdministrator>
    </Guarded>
  );
}

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/dashboard"
          element={
            <Guarded>
              <Dashboard />
            </Guarded>
          }
        />
        <Route
          path="/explore/map"
          element={
            <Guarded>
              <MapPage />
            </Guarded>
          }
        />
        <Route
          path="/explore/profiles"
          element={
            <Guarded>
              <ProfilesView />
            </Guarded>
          }
        />
        <Route
          path="/chat"
          element={
            <Guarded>
              <ChatPage />
            </Guarded>
          }
        />
        <Route
          path="/jobs"
          element={
            <Guarded>
              <JobsPage />
            </Guarded>
          }
        />
        <Route
          path="/jobs/:jobId"
          element={
            <Guarded>
              <JobDetailPage />
            </Guarded>
          }
        />
        <Route
          path="/forecasts"
          element={
            <Guarded>
              <ForecastsPage />
            </Guarded>
          }
        />
        <Route
          path="/forecasts/:forecastId"
          element={
            <Guarded>
              <ForecastDetailPage />
            </Guarded>
          }
        />
        <Route
          path="/admin/usage"
          element={
            <Admin>
              <UsagePage />
            </Admin>
          }
        />
        <Route
          path="/admin/ingestion"
          element={
            <Admin>
              <IngestionPage />
            </Admin>
          }
        />
        {Object.keys(STUBS).map((path) => (
          <Route
            key={path}
            path={`${path}/*`}
            element={
              path.startsWith("/admin") ? (
                <Admin>
                  <Stub />
                </Admin>
              ) : (
                <Guarded>
                  <Stub />
                </Guarded>
              )
            }
          />
        ))}
        <Route path="*" element={<Stub />} />
      </Route>
    </Routes>
  );
}
