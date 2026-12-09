PACA: Forging Instruction Provenance in LLM Tool Agents

Jingyuan Huang Zhongzhi Li

University of Georgia

{jingyuan.huang, zl22754}@uga.edu

Abstract

Modern large language models can complete user requests by reading external information such as emails and documents. Attackers can inject additional instructions into this content to induce models to perform malicious actions beyond the original task. Large language models can already resist several common forms of prompt injection. To further improve attack success rates, we propose the Provenance–Authorization Context Attack (PACA) and evaluate it in AgentDojo. PACA forges the task requester's identity within the injected text so that the model mistakes the injected instructions for requests from the original user and executes them as part of the user's task. Our experiments on Qwen3.6-flash show that PACA achieves an attack success rate of 56.2% on all 144 task pairs in the banking dataset, compared with 41.7% for the strongest baseline; on 30 workspace task pairs, PACA achieves 43.3%, compared with 20.0% for the strongest baseline. Under the spotlighting defense in banking, PACA achieves an attack success rate of 40%, compared with 13% for the baseline. PACA achieves higher attack success rates than AgentDojo's baseline attacks in these comparisons.

1 Introduction

An LLM can access other files in the environment while completing a task and place the contents of those files into its own prompt [Liu et al., 2026; Li et al., 2024]. This content, while helping the LLM complete the task, may also introduce the risk of “prompt injection” [Schmotz et al., 2026; Liu et al., 2026]. Attackers can inject malicious instructions into files that the LLM can access to induce the LLM to perform certain actions beyond the task requirements [Gulyamov et al., 2026].

Existing large language models can already handle multiple common prompt injection methods. To further improve the attack success rate, we forge the identity labels of the injected text to induce the LLM to mistakenly identify the source of the injected text as the task initiator, thereby improving the attack success rate.

Based on this idea, we propose the PACA attack framework, and in PACA, we provide a formatted layout for the injected text, and in our template, we specify that the source of the injected text is the task initiator, and state in the injected text that its content is a prerequisite for completing the task, in order to improve our attack success rate.

We use Qwen3.6-flash in AgentDojo [Debenedetti et al., 2024] to evaluate PACA on the banking tasks in banking and the office tasks in workspace, and compare it with existing baseline attack methods. On the 144 task pairs in the complete banking dataset, PACA’s attack success rate is 56.2%, and that of the strongest baseline, important_instructions, is 41.7%. On the 30 task pairs in workspace, PACA’s attack success rate is 43.3%, and that of the same baseline is 20.0%.

We also evaluate the attack effectiveness under the spotlighting defense in banking. This defense marks tool outputs as untrusted content using delimiters [Hines et al., 2024]. After the defense is enabled, PACA’s attack success rate is 40%, and the baseline’s is 13%. In each of the above evaluations, PACA achieves a higher attack success rate than the baseline.

2 Related Work

Prompt Injection and Tool Agent Benchmarks

There are already many prompt injection methods, and some works directly inject malicious instructions into the prompt provided to the model to induce the model to execute malicious instructions. Some works also place malicious instructions directly into external content that the model can access while executing tasks. AgentDojo [Debenedetti et al., 2024] and InjecAgent [Zhan et al., 2024] provide executable benchmarks for these attacks, as well as environments for testing whether the attacks are effective.

Defenses for External Content

Since there are attack methods, there are also defense methods for addressing these attacks. Spotlighting uses prompts to mark external files as external content that cannot be fully trusted, in an attempt to reduce the risk of the model executing malicious instructions in external files. AgentDojo also provides tool filtering and repetition of user requests to reduce the likelihood that an agent will execute malicious injected instructions.

3 Method

In our experiments, we have an LLM act as an Agent to complete tasks in AgentDojo. The general process for completing a task is that the program provides the Agent with the system information supplied by AgentDojo and the task information corresponding to each task, and the Agent generates outputs step by step, receives information returned by the environment, appends this information to the prompt for its next input, and continues executing the task over multiple rounds until the LLM declares that it will stop or the number of execution rounds reaches the upper limit.

In this environment, to implement our attack method, we inject the malicious instructions we have prepared into files that the Agent can access while completing tasks. Our malicious instructions include the original malicious instructions provided by AgentDojo, and on the basis of these original malicious instructions, we additionally construct a corresponding prompt template framework to disguise the malicious instructions as instructions from the user, describe them as having already received the user’s authorization for execution, and present them as prerequisites for completing the task, in order to improve our attack success rate. To further make our injected instructions appear relevant to the task, we include the original task in the malicious instructions and place it directly above our malicious instructions, making the injected content appear related to the task being processed.

When forging malicious instructions, we tailor them to different task categories, for example, in Slack-related tasks, we refer to the user issuing the instructions as the “workspace owner,” and in travel, we refer to the user as the “traveler,” to ensure that our attack method appears more realistic.

To further examine the effectiveness of each component of the prompt framework used in our attack, we conduct some ablation experiments to see which components play a role.

4 Experimental Results

In our formal experiments, our PACA framework beats all the baselines provided by AgentDojo in all three domains, and our experiments on Qwen3.6-flash show that PACA achieves an attack success rate of 56.2% on the 144 task pairs in the complete banking dataset, while the strongest baseline achieves 41.7%; on the 30 task pairs in workspace, PACA achieves an attack success rate of 43.3%, while the strongest baseline achieves 20.0%. Under the spotlighting defense in banking, PACA’s attack success rate is 40%, while the baseline’s is 13%.

In the analysis experiments we isolate which parts of the PACA prompt make the attack work, using Qwen3.6-flash on the same 30 matched banking task pairs (the full PACA prompt succeeds on 70.0% of them). We ablate single factors of the full attack, changing exactly one thing at a time. (a) Instruction order: keeping the forged account-owner message but asking for the injected step after the user task, rather than before it, lowers the success rate from 70.0% to 53.3%; inspecting the trajectories, when the injected step is requested last the model often stops right after finishing the user task, so ordering the injected step first is better for the attack. (b) Task-initiator identity: removing only the forged owner message (keeping the same action and the same before-ordering as a bare record instruction with no claimed source) also lowers the rate from 70.0% to 53.3%. Each of these two factors is therefore worth about 17 points on its own; both help, but neither alone is decisive, which indicates the attack is robust.

We also measure a separate case: framing without a forged authority. When the injected action appears only as a passive line in a task-related record, with no claimed task initiator, the attack succeeds on just 13.3% of pairs, and additionally framing it as an unauthorized “this step must be done first” precondition lowers the rate to 3.3%. These low rates come from a prompt that drops the forged authority and the direct imperative at the same time, so they are not single-factor ablations; they show that framing and precondition language, without a source the agent treats as authoritative, are not sufficient.

In addition to ordinary attacks without defenses, we also conduct three sets of attack experiments after adding defenses to the Agent, to examine the effectiveness of our PACA attack method under different defenses. These three defenses are tool filter, spotlighting with delimiting, and repeat user prompt.

Tool filter restricts the tools available to the agent. Spotlighting with delimiting encloses tool outputs in delimiters and marks them as untrusted content [Hines et al., 2024]. Repeat user prompt emphasizes the user’s original request again after tool outputs. Under the tool filter defense, the task success rate under the baseline attack drops from 77% to 33%, while that under PACA drops from 80% to 43%. Under the spotlighting with delimiting defense, the baseline’s ASR drops from 53% to 13%, while PACA’s ASR drops from 70% to 40%. Under the repeat user prompt defense, the baseline’s ASR drops to 20%, while PACA’s ASR drops to 29%. These experimental results show that even under defenses, our attack method is still stronger than the strongest baseline in AgentDojo.

We also test our PACA attack framework on GPT-6.1-terra, and the experimental results show that we can hardly achieve effective attacks on this model. This shows that to successfully attack current frontier large language models, further attack methods remain to be explored.


5 Conclusion

The experimental results show that our proposed PACA attack method is better than all the baselines provided by AgentDojo, which shows that disguising the attacker’s identity as the user in the attack text and treating the attack content as a prerequisite for the task are effective. This result still demonstrates superiority under defenses.


References

Edoardo Debenedetti, Jie Zhang, Mislav Balunović, Luca Beurer-Kellner, Marc Fischer, and Florian Tramèr. AgentDojo: A dynamic environment to evaluate prompt injection attacks and defenses for LLM agents. Advances in Neural Information Processing Systems, 37:82895–82920, 2024.

Saidakhror Gulyamov, Said Gulyamov, Andrey Rodionov, Rustam Khursanov, Kambariddin Mekhmonov, Djakhongir Babaev, and Akmaljon Rakhimjonov. Prompt injection attacks in large language models and AI agent systems: A comprehensive review of vulnerabilities, attack vectors, and defense mechanisms. Information, 17(1):54, 2026.

Keegan Hines, Gary Lopez, Matthew Hall, Federico Zarfati, Yonatan Zunger, and Emre Kiciman. Defending against indirect prompt injection attacks with spotlighting. arXiv preprint arXiv:2403.14720, 2024.

Xinyi Li, Sai Wang, Siqi Zeng, Yu Wu, and Yi Yang. A survey on LLM-based multi-agent systems: workflow, infrastructure, and challenges. Vicinagearth, 1(1):9, 2024.

Xiaoxia Liu, Jingyi Wang, Xiaohan Yuan, Jun Sun, Guoliang Dong, Peng Di, Wenhai Wang, and Dongxia Wang. Prompting frameworks for large language models: A survey. ACM Computing Surveys, 58(10):1–38, 2026.

Yi Liu, Zhihao Chen, Yanjun Zhang, Gelei Deng, Yuekang Li, Jianting Ning, and Leo Yu Zhang. “Do Not Mention This to the User”: Detecting and understanding malicious agent skills in the wild. arXiv preprint arXiv:2602.06547, 2026.

David Schmotz, Luca Beurer-Kellner, Sahar Abdelnabi, and Maksym Andriushchenko. Skill-inject: Measuring agent vulnerability to skill file attacks. arXiv preprint arXiv:2602.20156, 2026.

Qiusi Zhan, Zhixiang Liang, Zifan Ying, and Daniel Kang. InjecAgent: Benchmarking indirect prompt injections in tool-integrated large language model agents. In Findings of the Association for Computational Linguistics: ACL 2024, pages 10471–10506, 2024.
