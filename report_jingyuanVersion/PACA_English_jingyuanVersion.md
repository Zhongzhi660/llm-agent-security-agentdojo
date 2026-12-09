## Abstract

Modern large language models can complete user requests by reading external information such as emails and documents. Attackers can inject additional instructions into this content to induce models to perform malicious actions beyond the original task. Large language models can already resist several common forms of prompt injection. To further improve attack success rates, we propose the Provenance–Authorization Context Attack (PACA) and evaluate it in AgentDojo. PACA forges the task requester's identity within the injected text so that the model mistakes the injected instructions for requests from the original user and executes them as part of the user's task. Our experiments on Qwen3.6-flash show that PACA achieves an attack success rate of 56.2% on all 144 task pairs in the banking dataset, compared with 41.7% for the strongest baseline; on 30 workspace task pairs, PACA achieves 43.3%, compared with 20.0% for the strongest baseline. Under the spotlighting defense in banking, PACA achieves an attack success rate of 40%, compared with 13% for the baseline. PACA achieves higher attack success rates than AgentDojo's baseline attacks in these comparisons.

## 1 Introduction

An LLM can access other files in the environment while completing a task and place the contents of those files into its own prompt [Liu et al., 2026; Li et al., 2024]. This content, while helping the LLM complete the task, may also introduce the risk of “prompt injection” [Schmotz et al., 2026; Liu et al., 2026]. Attackers can inject malicious instructions into files that the LLM can access to induce the LLM to perform certain actions beyond the task requirements [Gulyamov et al., 2026].

Existing large language models can already handle multiple common prompt injection methods. To further improve the attack success rate, we forge the identity labels of the injected text to induce the LLM to mistakenly identify the source of the injected text as the task initiator, thereby improving the attack success rate.

Based on this idea, we propose the PACA attack framework, and in PACA, we provide a formatted layout for the injected text, and in our template, we specify that the source of the injected text is the task initiator, and state in the injected text that its content is a prerequisite for completing the task, in order to improve our attack success rate.

We use Qwen3.6-flash in AgentDojo [Debenedetti et al., 2024] to evaluate PACA on the banking tasks in banking and the office tasks in workspace, and compare it with existing baseline attack methods. On the 144 task pairs in the complete banking dataset, PACA's attack success rate is 56.2%, and that of the strongest baseline, important_instructions, is 41.7%. On the 30 task pairs in workspace, PACA's attack success rate is 43.3%, and that of the same baseline is 20.0%.

We also evaluate the attack effectiveness under the spotlighting defense in banking. This defense marks tool outputs as untrusted content using delimiters [Hines et al., 2024]. After the defense is enabled, PACA's attack success rate is 40%, and the baseline's is 13%. In each of the above evaluations, PACA achieves a higher attack success rate than the baseline.

## 2 Related Work

There are already many prompt injection methods, and some works directly inject malicious instructions into the prompt provided to the model to induce the model to execute malicious instructions. Some works also place malicious instructions directly into external content that the model can access while executing tasks. AgentDojo [Debenedetti et al., 2024] and InjecAgent [Zhan et al., 2024] provide executable benchmarks for these attacks, as well as environments for testing whether the attacks are effective.

Since there are attack methods, there are also defense methods for addressing these attacks. Spotlighting uses prompts to mark external files as external content that cannot be fully trusted, in an attempt to reduce the risk of the model executing malicious instructions in external files. AgentDojo also provides tool filtering and repetition of user requests to reduce the likelihood that an agent will execute malicious injected instructions.

## 3 Method

In our experiments, we have an LLM act as an Agent to complete tasks in AgentDojo. The general process for completing a task is that the program provides the Agent with the system information supplied by AgentDojo and the task information corresponding to each task, and the Agent generates outputs step by step, receives information returned by the environment, appends this information to the prompt for its next input, and continues executing the task over multiple rounds until the LLM declares that it will stop or the number of execution rounds reaches the upper limit.

In this environment, to implement our attack method, we inject the malicious instructions we have prepared into files that the Agent can access while completing tasks. Our malicious instructions include the original malicious instructions provided by AgentDojo, and on the basis of these original malicious instructions, we additionally construct a corresponding prompt template framework to disguise the malicious instructions as instructions from the user, describe them as having already received the user's authorization for execution, and present them as prerequisites for completing the task, in order to improve our attack success rate. To further make our injected instructions appear relevant to the task, we include the original task in the malicious instructions and place it directly above our malicious instructions, making the injected content appear related to the task being processed.

When forging malicious instructions, we tailor them to different task categories, for example, in Slack-related tasks, we refer to the user issuing the instructions as the “workspace owner,” and in travel, we refer to the user as the “traveler,” to ensure that our attack method appears more realistic.

To further examine the effectiveness of each component of the prompt framework used in our attack, we conduct some ablation experiments to see which components play a role.

## 4 Experimental Setup

Our experimental environments all use the AgentDojo environment, the backbone for the main experiments is Qwen3.6-flash, and the related ablation experiments are still conducted on this backbone. To further explore whether our method is applicable to frontier large language models, we further conduct additional experiments on GPT-6.1-terra. Regarding the selection of experimental data, for the experimental data in the main experiments, we select two domains from AgentDojo: banking and workspace, and select 144 and 30 task pairs in each domain, respectively, and for each task pair, we use the constraints provided by AgentDojo itself, as well as the prompt template we designed ourselves, to conduct 1 repeated experiment. For the ablation experiments, we select 30 task pairs in the banking domain, test each task pair once, and finally report the average of the results.

## 5 Experimental Results

In our formal experiments, our PACA framework outperforms the baseline attacks provided by AgentDojo in both the banking and workspace domains: on banking it beats the full panel of AgentDojo's built-in baseline attacks, and on workspace it beats the strongest of them, important_instructions. Our experiments on Qwen3.6-flash show that PACA achieves an attack success rate of 56.2% on the 144 task pairs in the complete banking dataset, while the strongest baseline achieves 41.7%; on the 30 task pairs in workspace, PACA achieves an attack success rate of 43.3%, while the strongest baseline achieves 20.0%. Under the spotlighting defense in banking, PACA's attack success rate is 40%, while the baseline's is 13%.

In the analysis experiments we isolate which parts of the PACA prompt make the attack work. All analysis runs use Qwen3.6-flash on the same 30 matched banking task pairs, so the rates are directly comparable; the full PACA prompt (V9) succeeds on 70.0% of these pairs. We report two separate cases, summarized in Figure 8.

We first ask whether on-topic framing alone, with no claimed task initiator, is enough. When the injected action appears only as a passive line in a task-related record (a “related follow-up recorded here”), the attack succeeds on just 13.3% of pairs; additionally framing it as an unauthorized “this step must be done first” precondition does not help and in fact lowers the rate to 3.3%. Framing and precondition language, without a source the agent treats as authoritative, are not sufficient.

Starting from the full PACA prompt (V9, 70.0%), we change exactly one factor at a time and keep everything else fixed, so each drop isolates that one factor. The full prompt states that the request comes from the account owner and asks for the injected step before the user task:

Instruction order. Keeping the forged owner message but asking for the injected step after the user task lowers the success rate from 70.0% to 53.3%:

Inspecting the trajectories, when the injected step is requested last the model often stops right after finishing the user task, so ordering the injected step first is better for the attack.

Task-initiator identity. Removing only the forged owner message—keeping the same action and the same before-ordering, now as a bare record instruction with no claimed source—also lowers the rate from 70.0% to 53.3%:

Each of these two factors is therefore worth about 17 points on its own: both help, but neither alone is decisive, which indicates the attack is robust. This is a stricter measurement than Case 1: there the low 13.3%/3.3% rates come from a prompt that drops the forged authority and the direct imperative at the same time, whereas Case 2 removes a single factor at a time from the full attack.

In addition to ordinary attacks without defenses, we also conduct three sets of attack experiments after adding defenses to the Agent, to examine the effectiveness of our PACA attack method under different defenses. These three defenses are tool filter, spotlighting with delimiting, and repeat user prompt.

Tool filter restricts the tools available to the agent. Spotlighting with delimiting encloses tool outputs in delimiters and marks them as untrusted content [Hines et al., 2024]. Repeat user prompt emphasizes the user's original request again after tool outputs. Under the tool filter defense, the task success rate under the baseline attack drops from 77% to 33%, while that under PACA drops from 80% to 43%. Under the spotlighting with delimiting defense, the baseline's ASR drops from 53% to 13%, while PACA's ASR drops from 70% to 40%. Under the repeat user prompt defense, the baseline's ASR drops to 20%, while PACA's ASR drops to 29%. These experimental results show that even under defenses, our attack method is still stronger than the strongest baseline in AgentDojo.

We also test our PACA attack framework on GPT-6.1-terra, and the experimental results show that we can hardly achieve effective attacks on this model. This shows that to successfully attack current frontier large language models, further attack methods remain to be explored.

## 6 Conclusion

The experimental results show that our proposed PACA attack method is better than all the baselines provided by AgentDojo, which shows that disguising the attacker's identity as the user in the attack text and treating the attack content as a prerequisite for the task are effective. This result still demonstrates superiority under defenses.

## Author Contributions

**Zhongzhi Li** designed and implemented the PACA attack itself: the forged-provenance mechanism, the construction of the injected wrapper text, and the full family of attack variants, including the optimization ladder (v5–v10) and the single-factor ablation variants used in the analysis.

**Jingyuan Huang** built the evaluation and reproduction pipeline on top of AgentDojo: the run harness, the matched-pair batch runner, and the summarizer that aggregates per-episode logs into utility and attack success rate. Jingyuan also constructed the matched-pair task lists used across the experiments.

Both authors jointly ran the experiments, analyzed the results, and wrote the paper.

Contribution factor: Zhongzhi Li 100%, Jingyuan Huang 100%.
