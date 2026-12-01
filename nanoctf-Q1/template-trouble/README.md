# Template Trouble


WARNING : RCE Run in VM only.

NanoCTF web exploitation challenge: server-side template injection (SSTI) in an EJS preview renderer.

WARNING : RCE Run in VM only.

## Player access
- Open the LetterForge landing page.
- Submit a template to `POST /preview` as URL-encoded form data.
- The service renders the submitted template using EJS.

## Intended solve
The preview endpoint compiles user-controlled template source instead of treating it as data. Identify the template engine and use its expression syntax to access the process environment and recover the flag.

## Deployment


WARNING : RCE Run in VM only.

- Runtime: Node
- Build: `cd challs/template-trouble && npm install --omit=dev`
- Start: `cd challs/template-trouble && npm start`
- Environment: `FLAG`
- Health: `/health`

WARNING : RCE Run in VM only.

