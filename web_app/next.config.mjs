// Docker uses its own API; Vercel keeps its URL and calls the deployed Python service.
const singleService = process.env.DA301_STATIC_EXPORT === "1";
const frontendExport = process.env.DA301_FRONTEND_EXPORT === "1";
const vercelFrontend = process.env.VERCEL === "1";

export default {
  ...(singleService || frontendExport ? { output: "export" } : {}),
  ...(singleService ? { env: { NEXT_PUBLIC_API_URL: "" } }
    : vercelFrontend ? { env: { NEXT_PUBLIC_API_URL: "https://da301-tuoi-moi-ngay.onrender.com" } }
    : {}),
};
