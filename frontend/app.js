const $ = (id) => document.getElementById(id);
const esc = (s) => s.replace(/[&<>"']/g, (c) => (
  {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));

async function loadDemo() {
  const data = await (await fetch("/api/demo")).json();
  $("answer").value = data.answer;
  $("source").value = data.sources[0].text;
  render(data.result);
}

function render(result) {
  if (result.error) {
    $("results").innerHTML = `<p class="why">${esc(result.error)}</p>`;
    return;
  }
  const counts = result.counts;
  let html = `<div class="score"><b>${result.groundedness}%</b>
    <span>grounded. ${counts.supported} supported, ${counts.partial} partial,
    ${counts.unsupported} unsupported, across ${result.evidence_units}
    evidence units.</span></div>`;
  for (const claim of result.claims) {
    const extra = claim.unsupported_words.length
      ? ` Words in no source: ${claim.unsupported_words.join(", ")}.` : "";
    html += `<article class="claim">
      <span class="verdict ${claim.verdict}">${claim.verdict}
      ${claim.score.toFixed(2)}</span>
      <p>${esc(claim.claim)}</p>
      <p class="evidence">${esc(claim.evidence)}
      <span class="why">(${esc(claim.evidence_doc)})</span></p>
      <p class="why">${esc(claim.reason)}${esc(extra)}</p></article>`;
  }
  $("results").innerHTML = html;
}

$("demo").addEventListener("click", loadDemo);
$("check").addEventListener("click", async () => {
  $("status").textContent = "Checking...";
  try {
    const response = await fetch("/api/check", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        answer: $("answer").value,
        sources: [{title: "Source document", text: $("source").value}],
      }),
    });
    render(await response.json());
    $("status").textContent = "";
  } catch (error) {
    $("status").textContent = "The API is not reachable. Start the backend first.";
  }
});

loadDemo().catch(() => {
  $("status").textContent = "Start the backend, then load the example.";
});
