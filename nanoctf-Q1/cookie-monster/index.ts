
import { Elysia, t } from "elysia";
import { readFile } from "node:fs/promises";

const FLAG = "nanoCTF{c00k13s_4r3_n0t_4uth0r1z4t10n}";

const app = new Elysia()
  .get("/", async ({ cookie, set }) => {
    cookie.role.value ??= "user";
    set.headers["content-type"] = "text/html";
    return readFile("public/index.html", "utf8");
  })
  .get("/admin", ({ cookie, set }) => {
    if (cookie.role.value !== "admin") {
      set.status = 403;
      return {
        error: "Access denied",
        message: "You are not an administrator."
      };
    }

    return {
      message: "Welcome, administrator!",
      flag: FLAG
    };
  })
  .get("/robots.txt", () => {
    return "User-agent: *\nDisallow: /admin\n";
  })
  .listen(4000);

console.log(`Cookie Monster running at http://localhost:${app.server?.port}`);
