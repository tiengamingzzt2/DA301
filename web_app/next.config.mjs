// The Docker deployment serves the exported UI and FastAPI on the same origin.
const singleService = process.env.DA301_STATIC_EXPORT === "1";
const frontendExport = process.env.DA301_FRONTEND_EXPORT === "1";

export default singleService || frontendExport ? {
  output: "export",
  ...(singleService ? { env: { NEXT_PUBLIC_API_URL: "" } } : {}),
} : {};
