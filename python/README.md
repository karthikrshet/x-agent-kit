# x-agent-kit (Python)

Validate X (Twitter) posts, threads and git-based post queues, score drafts for reach, and draft threads with any LLM. Part of [x-agent-kit](https://github.com/karthikrshet/x-agent-kit).

```bash
pip install git+https://github.com/karthikrshet/x-agent-kit

x-validate queue x-queue.yaml
x-validate thread launch.thread.md
x-validate score "I cut CI from 14 min to 3. What's your slowest step?"

pip install "x-agent-kit[agent] @ git+https://github.com/karthikrshet/x-agent-kit"
x-draft README.md --provider kimi --model <kimi-model-id>
```

```python
from x_agent_kit import validate_text, validate_queue_file, score_post

validate_text("Shipping v1 today 🚀")          # [] means valid
validate_queue_file("x-queue.yaml").ok()        # True / False
score_post("Excited to share!!!").total         # 0-100
```

MIT © Karthik Rajesh Shet
