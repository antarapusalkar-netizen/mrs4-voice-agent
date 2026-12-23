# mrs4-voice-agent: Acko motor claim voice agent

**Call the agent:** https://antarapusalkar-netizen.github.io/mrs4-voice-agent/

Mesa School case study. Mock API and data. Not affiliated with or endorsed by Acko.

- Pitch deck: [docs/pitch_deck.pdf](docs/pitch_deck.pdf)
- One-page note (speed, cost per call, business case): [docs/one_pager.pdf](docs/one_pager.pdf)
- Eval set and test log: [test_log.md](test_log.md)
- Prompt: [agent/prompt.md](agent/prompt.md)
- Tool JSON: [agent/tools](agent/tools)
- Deploy through the Bolna API: copy `.env.example` to `.env`, fill it in, run `python3 deploy.py`

## Architecture

```mermaid
flowchart LR
    caller(["Caller<br/>English or Hindi"])
    stt["Speech to text<br/>en: Deepgram nova-3<br/>hi: Bolna syl"]
    llm["LLM<br/>google/gemma-4-26B-A4B-it<br/>(on Bolna)"]
    tts["Voice<br/>ElevenLabs eleven_turbo_v2_5<br/>Tripti"]

    caller -->|speech| stt --> llm --> tts -->|speech| caller

    llm <--> verify["verify_policy<br/>GET"]
    llm <--> status["get_claim_status<br/>GET"]
    llm <--> file["file_claim<br/>POST"]

    subgraph api["Claim API (mock)"]
        policies["/v1/insurance/policies"]
        claims["/v1/insurance/claims"]
    end

    verify <--> policies
    status <--> claims
    file <--> claims

    llm -.-> handoff["Handoff:<br/>announcement and end call<br/>(no live transfer)"]
```

The models and voice are set in [agent/agent_config.json](agent/agent_config.json). The three tools come from [agent/tools](agent/tools) and are added to the config by `deploy.py`. The handoff line is in [agent/prompt.md](agent/prompt.md).

Human handoff: as instructed by the evaluator, the agent says 'I am transferring you to a human' and ends the call. No live call transfer is connected.

As instructed: the agent announces the transfer and ends the call (no live transfer), and no Telegram or email message is sent.
