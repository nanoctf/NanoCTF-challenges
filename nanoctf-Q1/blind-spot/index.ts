
import { Elysia, t } from "elysia";
import { Database } from "bun:sqlite";

const db = new Database(":memory:");

const FLAG = "nanoCTF{bl1nd_1nj3ct10n_r3v34ls_s3cr3ts}";

db.run(`
  CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT
  );

  CREATE TABLE secrets (
    id INTEGER PRIMARY KEY,
    value TEXT
  );
`);

db.query("INSERT INTO users (username, password) VALUES (?, ?)")
  .run("admin", "not_the_flag");

db.query("INSERT INTO secrets (value) VALUES (?)")
  .run(FLAG);

const app = new Elysia()
  .get("/", async () => {
    return new Response(Bun.file("public/index.html"));
  })
  .get(
    "/api/lookup",
    ({ query }) => {
      try {
        // Intentionally vulnerable. Do not parameterize this query.
        const sql = `
          SELECT username FROM users
          WHERE username = '${query.name}'
          LIMIT 1
        `;

        const result = db.query(sql).get();

        return {
          found: !!result,
          message: result ? "Record found." : "No record found."
        };
      } catch {
        return {
          found: false,
          message: "No record found."
        };
      }
    },
    {
      query: t.Object({
        name: t.String()
      })
    }
  )
  .listen(Number(Bun.env.PORT || 4000));

console.log(`Blind Spot running on port ${app.server?.port}`);
