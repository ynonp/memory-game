const boardEl = document.getElementById("board");
const turnsEl = document.getElementById("turns");
const messageEl = document.getElementById("message");
const newGameBtn = document.getElementById("new-game");

let rows = 4;
let cols = 4;
let matched = new Set();
let busy = false;

function cellKey(row, col) {
    return `${row},${col}`;
}

function buildBoard() {
    boardEl.innerHTML = "";
    for (let row = 0; row < rows; row++) {
        for (let col = 0; col < cols; col++) {
            const btn = document.createElement("button");
            btn.className = "card";
            btn.dataset.row = row;
            btn.dataset.col = col;
            btn.textContent = "";
            btn.addEventListener("click", () => onCardClick(row, col));
            boardEl.appendChild(btn);
        }
    }
}

function cardEl(row, col) {
    return boardEl.querySelector(`[data-row="${row}"][data-col="${col}"]`);
}

function applyState(state) {
    rows = state.rows;
    cols = state.cols;
    matched = new Set(state.matched.map((c) => cellKey(c.row, c.col)));
    turnsEl.textContent = `Turns: ${state.turns}`;

    if (boardEl.children.length !== rows * cols) {
        buildBoard();
    }

    for (const cell of boardEl.children) {
        const row = Number(cell.dataset.row);
        const col = Number(cell.dataset.col);
        const key = cellKey(row, col);
        if (matched.has(key)) {
            const symbol = state.matched.find((c) => c.row === row && c.col === col).symbol;
            cell.textContent = symbol;
            cell.classList.add("matched");
            cell.classList.remove("flipped");
            cell.disabled = true;
        } else if (state.pending && state.pending.row === row && state.pending.col === col) {
            cell.classList.add("flipped");
            cell.disabled = true;
        } else {
            cell.textContent = "";
            cell.classList.remove("matched", "flipped");
            cell.disabled = false;
        }
    }

    if (state.won) {
        messageEl.textContent = `You won! You found all the pairs in ${state.turns} turns.`;
    }
}

async function fetchState() {
    const res = await fetch("/api/state");
    return res.json();
}

async function onCardClick(row, col) {
    if (busy) return;
    const cell = cardEl(row, col);
    if (cell.disabled) return;

    busy = true;
    messageEl.textContent = "";

    const res = await fetch("/api/flip", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ row, col }),
    });

    if (!res.ok) {
        busy = false;
        return;
    }

    const result = await res.json();

    if (result.status === "first") {
        cell.textContent = result.symbol;
        cell.classList.add("flipped");
        cell.disabled = true;
        busy = false;
        return;
    }

    // second flip: reveal it immediately, then resolve after a short pause
    cell.textContent = result.symbol;
    cell.classList.add("flipped");
    cell.disabled = true;

    setTimeout(async () => {
        if (result.status === "no-match") {
            const firstCell = cardEl(result.first.row, result.first.col);
            firstCell.textContent = "";
            firstCell.classList.remove("flipped");
            firstCell.disabled = false;
            cell.textContent = "";
            cell.classList.remove("flipped");
            cell.disabled = false;
        }
        turnsEl.textContent = `Turns: ${result.turns}`;
        if (result.status === "match") {
            const state = await fetchState();
            applyState(state);
        }
        if (result.won) {
            messageEl.textContent = `You won! You found all the pairs in ${result.turns} turns.`;
        }
        busy = false;
    }, 900);
}

newGameBtn.addEventListener("click", async () => {
    messageEl.textContent = "";
    const res = await fetch("/api/new", { method: "POST" });
    const state = await res.json();
    applyState(state);
});

(async () => {
    const state = await fetchState();
    applyState(state);
})();
