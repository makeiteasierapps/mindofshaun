## Agent skills
- Before planning or writing code, check .agents/skills/ and read every skill that applies to the task.
- Follow those skills' guidance over general habits. If a skill conflicts with this file, this file wins.
- In every plan, list which skills you used and how they shaped the plan.
- Install new skills only from official vendor or maintainer repos with `npx skills add <owner/repo> --skill <name>`, and keep skills-lock.json committed. Never install skills from local or temp paths.

## Decision layer

Jev answers typed questions about the conversation. Code decides. The writing model is unchanged, and `present_app_plan` stays an output tool that ends the run in one request.

One `system_one` call per chat message, from `server/app/decision.py`. Questions, criteria, and `ROUTER_HIDE_AT` live in that file. The client is created in the FastAPI lifespan only when `JEV_ENABLED` is true and `TYPESAFE_API_KEY` is set, and closed on shutdown.

Truth table:

- Jev disabled, missing key, timeout, or any error: fail open. `deps` stays empty, so every output tool is sent, same as before this layer.
- A guard Noul strictly above `JEV_GUARD_THRESHOLD` (default 0.7): block. Stream the canned reply. Do not call the writing model. Equal to the threshold is not a block. The band under the threshold is not a block. Either guard can block.
- Otherwise each registry Noul is read on its own. Above `0.3` exposes that output tool, including the unsettled band through 0.7. At or below `0.3` hides it.
- `PrepareOutputTools` in `server/app/agent.py` applies the exposed set. It does not name tools. No deps means show every output tool.
- Project Nouls are asked in that same `system_one` request, one per `ProjectRoute` in `PROJECTS`. Code ranks them by probability, highest first. A tie keeps registry order.
- The top project is the match only when its probability is strictly above `PROJECT_MATCH_THRESHOLD` (default 0.6) and the turn was not blocked. Equal to the threshold is not a match. A lower score is not a match. A blocked turn sends no match, even when a project score is high. Fail open sends no ranking and no match.

On-topic messages include Shaun's work, hiring him, an app the visitor wants, and personal questions about Shaun: his background, his interests, how he works, his career story, and what he is like to work with. Those personal questions are a false case on the `unrelated` guard. Private or sensitive questions (address, family details, finances, health, contact details other than the public ones) are not blocked. They pass the guard, and the writing model declines them without saying whether the information exists. Facts about Shaun come from `server/app/knowledge.md` and `server/app/personal.md`, loaded in that order, then the rules. `personal.md` is a template Shaun writes and approves. The loader strips HTML comments and TODO lines, then drops headings with nothing left, so those lines are not facts and are not sent to the model. A personal question whose answer is not in the files gets a plain "don't know" and the booking page. A missing work fact still uses "that's one for a call with Shaun".

Logs from `app.decision` are the outcome, each question id, each probability, latency in milliseconds, and on failure the exception type. Project scores use that same line. They never include message text or the Noul wording. The `typesafe_sdk` logger stays at WARNING so request bodies are not logged.

Env, read in `server/app/config.py`. Nothing calls TypeSafe until `JEV_ENABLED` is true.

- `TYPESAFE_API_KEY` — required in production only when the flag is on. Do not log or commit it.
- `JEV_ENABLED` — default off.
- `JEV_MODEL` — default `jev-1.14.0`.
- `JEV_TIMEOUT_SECONDS` — default `2`. Retries are off, so this is the whole wait.
- `JEV_GUARD_THRESHOLD` — default `0.7`. Raise it to block less often. Lower it to block more often.
- `PROJECT_MATCH_THRESHOLD` — default `0.6`. The page names a project only when the top score is strictly above this. Raise it to show a match less often.
- `SHOW_DECISION` — default off. When on, the stream includes a `data-decision` part and the chat shows a collapsed "How I decided" chip. The part has no message text. It includes `projects`: each project id and probability, highest first. The chip's expanded list shows those rows only because the part is present. A match is a separate `data-project` part, `{id, probability}` only, sent whenever there is a match, including when this flag is off.

Add a tool by appending one `ToolRoute` to `ROUTES` in `server/app/decision.py`: the output-tool name, the Noul statement, and the true and false criteria. `build_questions` and `exposed_names` already loop the tuple. No new branch. The tool must already be an output tool on the agent; the filter only hides tools, it does not register them.

Add a project by appending one `ProjectRoute` to `PROJECTS` in that same file, and one object with the same `id` in `src/content.js`. The route carries the id, the Noul statement, and the true and false criteria. `build_questions` and `rank_projects` already loop the tuple. No new ranking code.

Tune the router by editing `ROUTER_HIDE_AT` next to the questions. Tune the guard with `JEV_GUARD_THRESHOLD`. Tune the project match with `PROJECT_MATCH_THRESHOLD`. Do not fit these numbers to a handful of chats.

Tests use a fake Jev client and `FunctionModel`. They must not call the live Jev or xAI APIs.

Privacy copy on the chat field is unchanged: "Answers come from what Shaun's shared. Don't paste private info." The site does not tell visitors that nothing is logged. The agent module docstring says nothing here is logged, which matches our logs and not a send to TypeSafe. TypeSafe does not train on inputs or outputs, does not publish a fixed retention period, and keeps data as long as reasonably necessary. Zero data retention is available on request and deletes content once the response returns; one request cannot be deleted on its own. Proposed field note, not applied: "Answers come from what Shaun's shared. Your message is sent to the model that writes the reply and, when this check is on, to TypeSafe to score it. Don't paste private info."
