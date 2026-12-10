# Delux Art Studio production prompt

This reusable brief applies the supplied prompt framework to the studio assets, website and identity manual.

````
<final_prompt>
<role_and_task>
Build an internally consistent Russian-language Delux Art Studio website and editable SVG brand kit for owner and founder Kamila Ramazanova. Use Inside KIZO – Brand Book 02.pdf as the inspectable benchmark for a practical identity manual. Use the supplied Delux price boards and artwork to judge factual and visual fidelity. The site should reproduce the reference workshop browsing flow, use real Delux photographs, offer 15 individual product pages, and include a demonstrative sign-up form that never transmits data.
Assumptions: The Russian identity artwork and English studio name coexist. Private hosting is required. Money amounts are reproduced without inventing currency or billing units.
</role_and_task>
<context_pipeline>
Inspect the Delux media inventory, original price boards, studio photographs, confirmed founder portrait, and both master logo variants. Inspect the supplied KIZO book for its identity, application, product and production chapters. Inspect the existing Monfloer visual treatment for spacing, edges and typography. Compare actual content against the delivered site and generated manual.
Out of scope: live orders, payments, asserting Instagram content without access, and public production publishing.
Do not load: unrelated repositories, credentials, private messages, or client records.
</context_pipeline>
<harness_and_tools>
Use file inspection and visual renderers first. Use isolated source edits and deterministic build commands. Test browser flows locally. Use named GitHub and Vercel accounts only after deployment authorization and verification of access settings.
Split the book into identity, applications and products. Give an independent reviewer the reference and the actual renders without builder commentary. Compare matched pages without brand labels where that makes sense. Revise the largest substantive gap, verify new renders and seek a second opinion that challenges the result.
Test every site route on desktop and phone, verify all catalog prices and links, test that the signup form sends and stores nothing, and check light and dark logo renderings. Parse every SVG and verify it contains geometry with no embedded bitmap or remote dependency.
</harness_and_tools>
<rules_and_constraints>
Keep original files intact. Commit and push only to the explicitly authorized destination. Preserve private access and account ownership. Never ask for tokens in chat.
Use bounded retries. Try two repairs per observed failure, then a different documented approach. If access or verification remains blocked, retain local deliverables, report the exact failure, and request only the required intervention.
Keep the two differing Interior L source prices visible until the owner confirms the current amount. Do not invent dates, venues, reviews, credentials or affiliations.
</rules_and_constraints>
<output_schema>
Report status as complete, partial, blocked or failed. Link the finished site and SVG kit, distinguish verified publication from local work, state the comparison verdict and its strongest evidence, and identify any remaining owner decision.
Gauntlet: bar=Inside KIZO – Brand Book 02.pdf | verdict=win/lose/untested | largest gap=one evidenced finding.
</output_schema>
</final_prompt>
````
