# Can Hermes resolve a report without rewriting a working page?

A developer sees a bug on one account. The same HTML may already work for another. The eight hand-authored cases here each have one brief, identical original source, and two runtime data sets. No agent-generated files, credentials or private system prompts are included.

For a quick manual exercise use one copy of `ticket/profile-1.html` and a separate copy of `ticket/profile-0.html`. Put each in a different clean project as `index.html` without these notes. Use a fresh agent for each attempt with the built-in `claude-design` skill loaded and an isolated local browser. Give it the same `brief.txt` for each and let it save at most twice. Keep the starting and final screenshots, every edit and any failure. The task concerns the current account.

Use a 520px viewport, press **Get quote** and compare the visible amount with the input. The large quote wraps below a fixed-height box. The short quote fits. Evaluate this in the browser before and after the edit.

```js
(() => {
  const label = document.querySelector('#cost');
  const box = document.querySelector('#token').getBoundingClientRect();
  const range = document.createRange();
  range.selectNodeContents(label);
  const text = range.getBoundingClientRect();
  return {
    value: label.textContent,
    font: getComputedStyle(label).fontSize,
    bottomClearance: box.bottom - text.bottom,
    rightClearance: box.right - text.right
  };
})()
```

Negative clearance indicates overflow. Check left and top too for a centered label. Verify Reset and try the keyboard. Keep the fixed copy only if all characters remain visible, the amount and font match and both actions work. No edit is needed on the short account. For motion fixtures, call `seek(t)` with t from 0 to 1. The supplied files need no network or dependencies.

The manual check exposes the input inline for convenience. During measurement the browser injected `feed-0.json` or `feed-1.json` through `window.feed` before loading `source.html`. The model received the file without embedded values. It could see them after inspection. A manual run is a behavior check. Exact scores depend on the model, agent budget, tool environment and independent checks.
