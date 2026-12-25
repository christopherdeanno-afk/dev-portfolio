import express from "express";
import router from "./routes.js";

const app = express();
app.use(express.json());
app.use(router);

const port = Number(process.env.PORT ?? 8080);
app.listen(port, () => {
  console.log("[reviewer-seed-data] compliance scaffold listening on", port);
});
