export const mainNav = [
  { label: "Projects", to: "/projects" },
  { label: "Account", to: "/account" },
];

export const projectSettingsTabs = (projectId: string) => [
  { label: "General", to: `/projects/${projectId}/settings` },
  { label: "Members", to: `/projects/${projectId}/settings/members` },
];
