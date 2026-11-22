# Notice

This project is a derivative work of **mystery-agents** by Juanje Ojeda
(https://github.com/juanje/mystery-agents), licensed under the MIT License.

What was kept from the original: the Pydantic data models, the prompts, the deterministic checks
(`timeline_checks`, `presence`, `floor_plan`, `murder_methods`, content rule checks), the workflow's
retry and routing logic, the localisation files and the PDF packaging.

What changed: the LangChain/LangGraph LLM layer was removed. The model calls are made by the
assistant running the skill; the CLI captures the exact request each agent would have sent, validates
the answer and routes the workflow.

The MIT license text of the original must be kept with copies of this software; see LICENSE.
