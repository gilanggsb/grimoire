// Deep links for the Teamboard mobile app (React Native). Links the app does
// not list here open in the phone's browser instead.
export const linking = {
  prefixes: ["teamboard://", "https://teamboard.example"],
  config: {
    screens: {
      Projects: "projects",
      Board: "projects/:projectId",
    },
  },
};
