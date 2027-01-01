# Talk to the AI

**Answers are better with the AI on.** Without it, the page only searches for words.

| | Without AI | With AI |
|---|---|---|
| How it finds | Words in the question | Uses the same search, then interprets the question |
| What you get | Ready texts, one per result | One answer written for your question |
| Several studies | You read and compare | It brings them together in one answer |
| "And in Brazil?" | Searches only these words | Considers the earlier questions |
| Excerpt and link to the article | Yes | Yes |
| Time | Immediate | Depends on your graphics card |

The comparison describes how each option works. The quality of the answers has not been measured yet. The model can make mistakes: open the source before citing.

## Turn it on in the browser

There is nothing to install and no account to create.

1. Open the [platform](https://emanuel-elias.github.io/persona-evidence/) in the browser you prefer (Chrome, Edge, Opera, Brave or Firefox), updated and on a computer. Personally, I prefer Brave.
2. Click **Ask a question**.
3. Click **Turn on the AI in this browser**.
4. Wait for 100%. The first time downloads more than 1 GB. After that, the model stays saved in the browser.
5. Write your question. **Answered by Qwen3.5 2B** appears below the box.

The AI runs on your computer, and the questions do not leave it. It uses about 2.2 GB of graphics card memory.

## Use a larger model with Ollama

With the project installed on your computer, you can use a larger model than the one in the browser:

```bash
ollama pull qwen3.5:4b
pev serve
```

Open <http://localhost:8020>. If Ollama is on, the conversation already uses the AI, with nothing to click.

## How to ask

- Ask one thing at a time: "What was the error in internet ads?"
- Name the subject: product, packaging, ad, pharmacy, medicine, election or Brazil.
- Continue the conversation: "And for new products?"

The AI answers only from the articles of this project. If they do not cover the subject, it should not answer.

## If it does not work

| What appears | What to do |
|---|---|
| This browser cannot run the AI | Update the browser. On Linux, Firefox does not turn on WebGPU by default yet. With an NVIDIA card on Linux, use Chrome 147 or newer. In Brave, turn off Shields for this page and try again |
| The AI could not be loaded | Check the internet and disk space, close other programs that use the graphics card and try again |
| The answer takes long | Close other programs that use the graphics card, or use Ollama |
| You are on a phone | Use a computer. Search without AI works on a phone |

To see whether the browser is ready, open `chrome://gpu` and look for the **WebGPU** line. In Firefox, open `about:support` and look for **WebGPU Default Adapter**.
