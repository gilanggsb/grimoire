import { createBrowserRouter } from "react-router-dom";
import { requireAuth, requireRole } from "./auth/guards";
import { LoginPage, SignupPage, ProjectsPage, BoardPage, GeneralSettingsPage, AccountPage } from "./pages/basic";
import { MembersPage } from "./pages/MembersPage";

export const router = createBrowserRouter([
  { path: "/login", element: <LoginPage /> },
  { path: "/signup", element: <SignupPage /> },
  { path: "/projects", loader: requireAuth, element: <ProjectsPage /> },
  { path: "/projects/:projectId", loader: requireAuth, element: <BoardPage /> },
  { path: "/projects/:projectId/settings", loader: requireRole("admin"), element: <GeneralSettingsPage /> },
  { path: "/projects/:projectId/settings/members", loader: requireRole("admin"), element: <MembersPage /> },
  { path: "/account", loader: requireAuth, element: <AccountPage /> },
]);
