// =====================================================================
// MOTIVATION: seeing how far you've come
//
//   1. Counting what you've done (workouts, won weeks, steps, lifts)
//   2. Road to Bali: milestones from your start to the trip
//   3. Rewards you set yourself for reaching a target
//   4. Sunday wins: a recap of your week, plus one tip for next week
//   5. Screens, Home cards and buttons
// =====================================================================

// ---------- 1. Counting ----------
// Every session, with its date.
function allSessions() {
  return Object.entries(fit().weeks).flatMap(([monday, w]) =>
    Object.entries(w.days).flatMap(([day, list]) => list.map((s) => ({ s, key: addDays(monday, WEEK_DAYS.indexOf(day)) }))));
}

// Workouts finished (gym, home, Pilates, runs, walks, surfs; not rest or posture care), on or after a date.
function workoutsDone(since = "0000") {
  return allSessions().filter(({ s, key }) => key >= since && s.status === "done" && s.type !== "rest" && !typeInfo(s.type).care).length;
}

// Weeks won (finished weeks only, plus this week once it's won), on or after a date.
function weeksWon(since = "0000") {
  return Object.keys(fit().weeks).filter((m) => m >= mondayOf(since) && (fit().weeks[m].planned) && weekScore(m).win).length;
}

// Days with 10,000 steps or more, on or after a date.
function bigStepDays(since = "0000") {
  return Object.entries(data.health).filter(([k, h]) => k >= since && h && h.steps >= 10000).length;
}

// ---------- 2. Road to Bali ----------
function milestones() {
  const list = [];
  [5, 10, 20, 30, 40].forEach((n) => list.push({ id: `w${n}`, text: `${n} workouts done`, have: workoutsDone(), need: n }));
  [1, 4, 8].forEach((n) => list.push({ id: `wk${n}`, text: n === 1 ? "First week won" : `${n} weeks won`, have: weeksWon(), need: n }));
  list.push({ id: "steps1", text: "First 10k-step day", have: bigStepDays(), need: 1 });
  list.push({ id: "steps10", text: "Ten 10k-step days", have: bigStepDays(), need: 10 });
  GOALS.forEach((g) => list.push({ id: `goal-${g.exercise}`, text: `${g.label} ${g.target}${g.unit.startsWith("kg") ? "kg" : ""}`, have: bestFor(g.exercise) || 0, need: g.target, weight: true }));
  return list.map((m) => ({ ...m, done: m.have >= m.need }));
}

// How far through the time from your start to Bali you are (0 to 1).
function journeyTime() {
  const start = data.settings.startDate, end = data.settings.baliDate;
  const total = Math.max(1, daysBetween(start, end));
  return Math.min(1, Math.max(0, daysBetween(start, todayKey()) / total));
}

function journeyHTML(full) {
  const ms = milestones();
  const done = ms.filter((m) => m.done);
  const next = ms.filter((m) => !m.done).sort((a, b) => (b.have / b.need) - (a.have / a.need)).slice(0, full ? 99 : 2);
  const days = daysBetween(todayKey(), data.settings.baliDate);
  const pct = Math.round(journeyTime() * 100);
  const reward = rewards().find((r) => !r.claimed);
  return `<div class="card journey-card">
      <div class="row between" style="margin-bottom:8px"><p class="label" style="margin:0">${icon("palm")} Road to Bali</p>
        ${full ? "" : `<a class="small muted plain-link" href="#journey">More ›</a>`}</div>
      <div class="journey-track"><span class="journey-fill" style="width:${pct}%"></span>
        ${ms.slice().sort((a, b) => b.done - a.done).map((m, i) => `<i class="journey-dot ${m.done ? "on" : ""}" style="left:${Math.round(((i + 1) / (ms.length + 1)) * 100)}%"></i>`).join("")}</div>
      <div class="row between small" style="margin:6px 0 10px"><span><b>${done.length}</b> of ${ms.length} milestones</span><span class="muted">${days > 0 ? `${days} days to go` : "Bali time"}</span></div>
      ${next.map((m) => `<div class="journey-next"><span class="grow">${esc(m.text)}</span><span class="small muted">${m.weight ? `${m.have || 0} of ${m.need}` : `${Math.min(m.have, m.need)}/${m.need}`}</span></div>
        <div class="bar"><span style="width:${Math.min(100, Math.round((m.have / m.need) * 100))}%"></span></div>`).join("")}
      ${!full && reward ? `<a class="journey-reward plain-link" href="#rewards">${icon("star")} <span class="grow">${esc(reward.text)}</span><span class="small muted">${Math.min(rewardHave(reward), reward.target)}/${reward.target}</span></a>` : ""}
      ${full && done.length ? `<p class="label" style="margin:14px 0 6px">Done</p>${done.map((m) => `<div class="journey-next done">${icon("check")} <span class="grow">${esc(m.text)}</span></div>`).join("")}` : ""}
    </div>`;
}

// ---------- 3. Rewards ----------
const REWARD_KINDS = {
  workouts: { label: "workouts", have: (since) => workoutsDone(since) },
  weeks: { label: "weeks won", have: (since) => weeksWon(since) },
  steps: { label: "10k-step days", have: (since) => bigStepDays(since) }
};
function rewards() { return data.rewards || (data.rewards = []); }
function rewardHave(r) { return (REWARD_KINDS[r.kind] || REWARD_KINDS.workouts).have(r.since); }
function rewardReady(r) { return !r.claimed && rewardHave(r) >= r.target; }

function rewardsScreen() {
  const list = rewards();
  const open = list.filter((r) => !r.claimed), claimed = list.filter((r) => r.claimed);
  return `
    ${topBar(backBtn("#journey"))}
    ${headline("Your", "rewards")}
    <p class="sub">Pick a treat for hitting a target. It counts from the day you add it.</p>
    ${open.length ? `<div class="card list-card">${open.map((r) => {
      const have = Math.min(rewardHave(r), r.target), ready = rewardReady(r);
      return `<div class="li reward-row ${ready ? "ready" : ""}">${icon("star", "tile")}
          <span class="grow"><b>${esc(r.text)}</b><span class="small muted block">${ready ? "Unlocked. You earned it." : `${have} of ${r.target} ${REWARD_KINDS[r.kind].label}`}</span>
            <span class="bar"><span style="width:${Math.round((have / r.target) * 100)}%"></span></span></span>
          ${ready ? `<button class="sm dark" data-action="reward-claim" data-id="${r.id}">Claim</button>` : `<button class="circ sm" data-action="reward-delete" data-id="${r.id}" aria-label="Delete">${icon("x")}</button>`}
        </div>`;
    }).join("")}</div>` : ""}
    <div class="card">
      <p class="label" style="margin-top:0">Add a reward</p>
      <label class="field">The treat<input id="reward-text" placeholder="e.g. New gym set, a massage"></label>
      <div class="row" style="gap:8px">
        <label class="field" style="max-width:110px">How many<input id="reward-target" type="number" inputmode="numeric" value="10"></label>
        <label class="field grow">Of what<select id="reward-kind">${Object.entries(REWARD_KINDS).map(([k, v]) => `<option value="${k}">${v.label}</option>`).join("")}</select></label>
      </div>
      <button class="full dark" data-action="reward-add">${icon("plus")} Add reward</button>
      <p class="small muted" style="margin:0">Ideas: 10 workouts for new gym gear, 4 weeks won for a massage, 10 big step days for a beach brunch.</p>
    </div>
    ${claimed.length ? `<details class="card drop-card"><summary class="li">${icon("check", "tile")}<span class="grow"><strong>Claimed</strong></span><span class="num">${claimed.length}</span>${icon("down", "chev")}</summary>
      <div class="drop-body">${claimed.map((r) => `<div class="li tight"><span class="grow">${esc(r.text)}<span class="small muted block">${niceDate(r.claimed)}</span></span></div>`).join("")}</div></details>` : ""}
  `;
}

// ---------- 4. Sunday wins ----------
// A summary of one week (Monday to Sunday).
function weekWins(monday) {
  const keys = weekKeys(monday);
  const sessions = keys.flatMap((k) => sessionsOn(k).filter((s) => s.status === "done").map((s) => ({ s, k })));
  const strength = sessions.filter(({ s }) => typeInfo(s.type).strength).length;
  const other = sessions.length - strength;
  const wks = fit().workouts.filter((w) => keys.includes(w.date));
  let kg = 0, sets = 0, pbs = [];
  wks.forEach((w) => w.exercises.forEach((e) => e.sets.forEach((x) => {
    if (!x.done) return;
    sets++;
    kg += (Number(x.w) || 0) * (Number(x.r) || 0);
    if (x.pb) pbs.push(`${(exById(e.ex) || { name: e.ex }).name} ${x.w}kg`);
  })));
  const health = keys.map((k) => [k, data.health[k]]).filter(([, h]) => h);
  const steps = health.filter(([, h]) => h.steps).sort((a, b) => b[1].steps - a[1].steps)[0];
  const sleeps = health.map(([, h]) => h.sleep).filter(Boolean);
  const sleep = sleeps.length ? Math.round((sleeps.reduce((a, b) => a + b, 0) / sleeps.length) * 10) / 10 : null;
  const focus = typeof dump === "function" ? dump().filter((t) => t.status === "done" && t.doneOn && keys.includes(t.doneOn)).length : 0;
  const score = weekScore(monday);
  return { monday, strength, other, kg: Math.round(kg), sets, pbs: [...new Set(pbs)], steps, sleep, focus, score };
}

// One gentle tip for next week, from the weakest spot.
function nextWeekTip(w) {
  const target = fit().targets.strength;
  if (w.strength < target) return `Aim for ${target} strength sessions next week. Plan them on Sunday and add them to your Calendar so you get a nudge.`;
  if (w.sleep && w.sleep < 7) return `Sleep averaged ${w.sleep}h. Getting to bed 30 minutes earlier will help your lifts and your mood.`;
  if (w.steps && w.steps[1].steps < (Number(data.settings.stepGoal) || 8000)) return "Steps were on the low side. A 20 minute walk after dinner a few nights would fix it.";
  return "That's a strong week. Keep the same plan and try adding a little weight to one lift.";
}

function recapHTML(monday, closable) {
  const w = weekWins(monday);
  const line = (ic, text) => `<li>${icon(ic)} <span>${text}</span></li>`;
  const items = [
    w.strength || w.other ? line("dumbbell", `<b>${w.strength}</b> strength session${w.strength === 1 ? "" : "s"}${w.other ? ` and <b>${w.other}</b> other (walks, surfs, Pilates)` : ""}`) : "",
    w.kg ? line("chart", `<b>${w.kg.toLocaleString()}kg</b> lifted over ${w.sets} sets`) : "",
    w.pbs.length ? line("star", `Personal best${w.pbs.length > 1 ? "s" : ""}: ${w.pbs.map(esc).join(", ")}`) : "",
    w.steps ? line("walk", `Best steps day: <b>${w.steps[1].steps.toLocaleString()}</b> on ${niceDate(w.steps[0]).slice(0, 3)}`) : "",
    w.sleep ? line("moon", `Sleep averaged <b>${w.sleep}h</b>`) : "",
    w.focus ? line("check", `<b>${w.focus}</b> brain dump item${w.focus === 1 ? "" : "s"} done`) : "",
    w.score.win ? line("check", "Week won") : ""
  ].filter(Boolean);
  return `<div class="card recap-card">
      <div class="row between" style="margin-bottom:6px"><p class="label" style="margin:0">${icon("star")} Your week's wins</p>
        ${closable ? `<button class="circ sm" data-action="recap-close" data-monday="${monday}" aria-label="Close">${icon("x")}</button>` : `<span class="small muted">${niceDate(monday).slice(4)} week</span>`}</div>
      ${items.length ? `<ul class="check-list">${items.join("")}</ul>` : `<p class="small">A quiet week. That's allowed. Next week is a fresh start.</p>`}
      <p class="small recap-tip">${icon("bolt", "warn")} <span>${esc(nextWeekTip(w))}</span></p>
    </div>`;
}

// Shown on Today from Sunday midday until you close it on Monday.
function recapDueMonday() {
  const now = new Date(), day = now.getDay();
  if (day === 0 && now.getHours() >= 12) return mondayOf(todayKey());
  if (day === 1) return mondayOf(addDays(todayKey(), -1));
  return null;
}
function recapHomeHTML() {
  const m = recapDueMonday();
  return m && data.settings.recapSeen !== m ? recapHTML(m, true) : "";
}

// ---------- 5. Screens, Home and buttons ----------
function journeyScreen() {
  const lastMonday = mondayOf(addDays(todayKey(), -7));
  return `
    ${topBar(backBtn("#home"))}
    ${headline("Road to", "Bali")}
    ${journeyHTML(true)}
    <a class="btn full" href="#rewards">${icon("star")} Your rewards${rewards().filter(rewardReady).length ? " (one to claim)" : ""}</a>
    <h3 class="sec-head">This week so far</h3>
    ${recapHTML(mondayOf(todayKey()), false)}
    <h3 class="sec-head">Last week</h3>
    ${recapHTML(lastMonday, false)}
  `;
}

// Celebrates a milestone or reward the first time it's reached.
function checkCelebrations() {
  const seen = data.settings.milestonesSeen || [];
  const fresh = milestones().filter((m) => m.done && !seen.includes(m.id));
  const ready = rewards().filter((r) => rewardReady(r) && !r.celebrated);
  if (!fresh.length && !ready.length) return;
  // The first time this runs, milestones you'd already reached count as seen: no confetti flood.
  if (!data.settings.milestonesStarted) {
    data.settings.milestonesStarted = true;
    data.settings.milestonesSeen = [...seen, ...fresh.map((m) => m.id)];
    saveData();
    if (!ready.length) return;
  }
  // Marked as seen only once the celebration actually shows on Today.
  setTimeout(() => {
    if ((location.hash.slice(1) || "home").split("/")[0] !== "home") return;
    data.settings.milestonesSeen = [...new Set([...(data.settings.milestonesSeen || []), ...fresh.map((m) => m.id)])];
    ready.forEach((r) => { r.celebrated = true; });
    saveData();
    if (typeof confettiBurst === "function") confettiBurst();
    toast(ready.length ? `Reward unlocked: ${ready[0].text}` : `Milestone: ${fresh[0].text}`);
  }, 300);
}

SCREENS.journey = journeyScreen;
SCREENS.rewards = rewardsScreen;
WIDGETS.journey = { name: "Road to Bali", icon: "palm", html: () => journeyHTML(false) };

// Add the Road to Bali card to Home once, under the trainer.
if (!data.settings.journeyAdded) {
  const home = data.settings.home || DEFAULT_HOME.slice();
  if (!home.includes("journey")) home.splice(home.indexOf("coach") + 1, 0, "journey");
  data.settings.home = home;
  data.settings.journeyAdded = true;
  saveData();
}

Object.assign(ACTIONS, {
  "reward-add"() {
    const text = document.getElementById("reward-text").value.trim();
    const target = Number(document.getElementById("reward-target").value);
    if (!text) return toast("What's the treat?");
    if (!(target > 0)) return toast("How many to unlock it?");
    rewards().push({ id: "rw" + Date.now().toString(36), text, kind: document.getElementById("reward-kind").value, target, since: todayKey(), claimed: null });
    saveData();
    toast("Reward added. Go earn it.");
    render();
  },
  "reward-claim"({ id }) {
    const r = rewards().find((x) => x.id === id);
    r.claimed = todayKey();
    saveData();
    if (typeof confettiBurst === "function") confettiBurst();
    toast("Enjoy it. You earned that.");
    render();
  },
  "reward-delete"({ id }) {
    if (!confirm("Delete this reward?")) return;
    data.rewards = rewards().filter((r) => r.id !== id);
    saveData();
    render();
  },
  "recap-close"({ monday }) {
    data.settings.recapSeen = monday;
    saveData();
    render();
  }
});
