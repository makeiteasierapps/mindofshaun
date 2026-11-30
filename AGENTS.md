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

Logs from `app.decision` are the outcome, each question id, each probability, latency in milliseconds, and on failure the exception type. They never include message text. The `typesafe_sdk` logger stays at WARNING so request bodies are not logged.

Env, read in `server/app/config.py`. Nothing calls TypeSafe until `JEV_ENABLED` is true.

- `TYPESAFE_API_KEY` — required in production only when the flag is on. Do not log or commit it.
- `JEV_ENABLED` — default off.
- `JEV_MODEL` — default `jev-1.14.0`.
- `JEV_TIMEOUT_SECONDS` — default `2`. Retries are off, so this is the whole wait.
- `JEV_GUARD_THRESHOLD` — default `0.7`. Raise it to block less often. Lower it to block more often.
- `SHOW_DECISION` — default off. When on, the stream includes a `data-decision` part and the chat shows a collapsed "How I decided" chip. The part has no message text.

Add a tool by appending one `ToolRoute` to `ROUTES` in `server/app/decision.py`: the output-tool name, the Noul statement, and the true and false criteria. `build_questions` and `exposed_names` already loop the tuple. No new branch. The tool must already be an output tool on the agent; the filter only hides tools, it does not register them.

Tune the router by editing `ROUTER_HIDE_AT` next to the questions. Tune the guard with `JEV_GUARD_THRESHOLD`. Do not fit either number to a handful of chats.

Tests use a fake Jev client and `FunctionModel`. They must not call the live Jev or Anthropic APIs.

Privacy copy on the chat field is unchanged: "Answers come from what Shaun's shared. Don't paste private info." The site does not tell visitors that nothing is logged. The agent module docstring says nothing here is logged, which matches our logs and not a send to TypeSafe. TypeSafe does not train on inputs or outputs, does not publish a fixed retention period, and keeps data as long as reasonably necessary. Zero data retention is available on request and deletes content once the response returns; one request cannot be deleted on its own. Proposed field note, not applied: "Answers come from what Shaun's shared. Your message is sent to the model that writes the reply and, when this check is on, to TypeSafe to score it. Don't paste private info."
