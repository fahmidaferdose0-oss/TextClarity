
const input = document.getElementById('inputText');
const results = document.getElementById('results');
const errorBox = document.getElementById('error');

input.addEventListener('input', () => {
    document.getElementById('charCount').textContent =
        `${input.value.length} characters`;
});

async function send(url) {
    errorBox.textContent = '';

    if (!input.value.trim()) {
        errorBox.textContent = 'Please enter some text first.';
        return null;
    }

    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: input.value
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Request failed');
        }

        return data;

    } catch (error) {
        errorBox.textContent = 'Error: ' + error.message;
        return null;
    }
}

const esc = value => String(value).replace(/[&<>"']/g, char => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
}[char]));

document.getElementById('analyzeBtn').onclick = async () => {
    const d = await send('/api/analyze');

    if (!d) return;

    results.classList.remove('hidden');

    document.getElementById('words').textContent = d.word_count;
    document.getElementById('sentences').textContent = d.sentence_count;
    document.getElementById('unique').textContent = d.unique_words;

    document.getElementById('repeated').innerHTML =
        d.repeated_words.length
            ? d.repeated_words.map(x =>
                `<span class="tag">${esc(x.word)} · ${x.count}×</span>`
              ).join('')
            : 'No repeated content words found.';

    document.getElementById('longSentences').innerHTML =
        d.long_sentences.length
            ? d.long_sentences.map(x =>
                `<div class="review">${esc(x.sentence)}
                <small>${x.word_count} words · ${esc(x.reason)}</small></div>`
              ).join('')
            : 'No sentences found.';

    document.getElementById('posTags').innerHTML =
        d.pos_tags.map(x =>
            `<span>${esc(x.token)} <b>${esc(x.pos)}</b></span>`
        ).join('');

    document.getElementById('readability').textContent =
        `Average words per sentence: ${d.readability.average_words_per_sentence} · Average syllables per word: ${d.readability.average_syllables_per_word}`;

    document.getElementById('nlpStatus').textContent = d.nlp_status;
};

document.getElementById('improveBtn').onclick = async () => {
    const d = await send('/api/improve');

    if (!d) return;

    results.classList.remove('hidden');

    document.getElementById('outputPanel').classList.remove('hidden');
    document.getElementById('outputText').textContent = d.improved;

    document.getElementById('metrics').innerHTML =
        `<span class="metric">Word overlap estimate: ${d.similarity}</span>
        <span class="metric">Edit distance: ${d.edit_distance}</span>
        <span class="metric">Avg. words/sentence: ${d.readability.average_words_per_sentence}</span>`;

    document.getElementById('changeNote').textContent =
        (d.changes.length
            ? `${d.changes.length} clarity edit type(s) applied. `
            : 'No automatic edits were needed. ') + d.note;

    document.getElementById('outputPanel').scrollIntoView({
        behavior: 'smooth',
        block: 'nearest'
    });
};

document.getElementById('clearBtn').onclick = () => {
    input.value = '';

    document.getElementById('charCount').textContent = '0 characters';

    results.classList.add('hidden');
    document.getElementById('outputPanel').classList.add('hidden');

    errorBox.textContent = '';
};

document.getElementById('copyBtn').onclick = async () => {
    try {
        await navigator.clipboard.writeText(
            document.getElementById('outputText').textContent
        );

        const btn = document.getElementById('copyBtn');
        btn.textContent = 'Copied!';

        setTimeout(() => {
            btn.textContent = 'Copy text';
        }, 2000);

    } catch (error) {
        errorBox.textContent = 'Unable to copy text. Please try again.';
    }
};
