# Notebook Diagnostic Prompts

## 1. Kernel Crash / Unresponsive
**Prompt:** "My Jupyter kernel keeps crashing or hanging. The code causing it is: [PASTE CODE]. The error log is: [PASTE REDACTED LOG]. Please diagnose the likely cause (e.g., memory exhaustion, infinite loop) and provide a fix."

## 2. Out-of-Order Execution
**Prompt:** "I suspect my notebook has out-of-order execution issues. Here is the `execution_count` sequence: [PASTE SEQUENCE]. How can I refactor this to ensure deterministic execution?"

## 3. Hidden State & Ghost Variables
**Prompt:** "My notebook behaves differently when restarted. I suspect hidden state or ghost variables. How can I audit my variables and clean my namespace without restarting everything?"

## 4. Memory Leak / RAM Penuh
**Prompt:** "My RAM is filling up. I've included the `tracemalloc` output: [PASTE OUTPUT]. What objects are likely leaking and how do I apply `gc.collect()` effectively here?"

## 5. Inline Display / Matplotlib Failure
**Prompt:** "My matplotlib plots are not showing inline. I am using `%matplotlib inline`. Here is my import block: [PASTE CODE]. What is missing?"

## 6. Google Colab GPU Unavailable
**Prompt:** "I'm trying to use a GPU on Colab but `torch.cuda.is_available()` returns False. My runtime type is set to [RUNTIME TYPE]. How do I troubleshoot this?"

## 7. Google Colab Ephemeral Storage & Drive Mount
**Prompt:** "I lost my files because Colab's ephemeral storage reset. How do I properly mount Google Drive and configure a working directory to persist data securely?"

*Note: Always redact API keys, passwords, and sensitive project data before pasting logs.*