# Jupyter Notebook Diagnostic Prompts

## 1. Kernel Crash / Unresponsive
"My Jupyter kernel crashed. Here is the redacted log. Please provide steps to diagnose memory limits or conflicting C-extensions. Do not ask for secrets."
## 2. Out-of-order Cell Execution
"My notebook runs out of order. I ran cell [X] then cell [Y]. Here is the execution_count state. How to enforce top-to-bottom execution?"
## 3. Hidden State & Stale Variables
"My notebook produces different results on restart. I suspect hidden state. How to use Kernel > Restart & Run All to verify?"
## 4. Memory Leak & RAM Exhaustion
"My kernel RAM spikes to OOM. Here is the tracemalloc output (redacted). How to optimize dataframe memory?"
## 5. Output/Display Failure
"My plots are not showing. Output is empty for cell [X]. I am using `%matplotlib inline`. What is wrong?"
## 6. Colab GPU Unavailable
"Colab says 'GPU unavailable'. Here is the runtime type. What are dynamic fallback strategies without pip installing?"
## 7. Colab Drive Mount / Ephemeral Loss
"My Colab Drive unmounted. I lost files in `/content`. How to persist data safely given Drive is not SSOT?"