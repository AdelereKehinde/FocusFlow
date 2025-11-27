// copy tag
(() => {
  const ws = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/ws");

  ws.addEventListener("open", () => {
    // keepalive
    setInterval(() => ws.send("ping"), 20000);
  });

  ws.addEventListener("message", (ev) => {
    try {
      const data = JSON.parse(ev.data);
      handleIncoming(data);
    } catch (e) { console.error(e) }
  });

  function handleIncoming(msg){
    const list = document.getElementById("todoList");
    if(!list) return;
    if(msg.action === "create"){
      const t = msg.todo;
      const li = createListItem(t);
      list.prepend(li);
    } else if(msg.action === "toggle"){
      const id = msg.todo.id;
      const el = list.querySelector(`li[data-id='${id}']`);
      if(el){
        el.classList.toggle("done", msg.todo.done);
      }
    } else if(msg.action === "delete"){
      const id = msg.todo.id;
      const el = list.querySelector(`li[data-id='${id}']`);
      if(el) el.remove();
    } else if(msg.action === "edit"){
      const t = msg.todo;
      const el = list.querySelector(`li[data-id='${t.id}']`);
      if(el){
        el.querySelector(".title").textContent = t.title;
        const meta = el.querySelector(".meta");
        if(meta) meta.textContent = (t.description || "") + " • " + new Date(t.updated_at || t.created_at).toLocaleString();
      }
    }
  }

  function createListItem(t){
    const li = document.createElement("li");
    li.className = "todo";
    if(t.done) li.classList.add("done");
    li.dataset.id = t.id;
    li.innerHTML = `
      <div class="mid">
        <div class="title">${escapeHtml(t.title)}</div>
        <div class="meta">${escapeHtml(t.description||"")} • ${new Date(t.created_at).toLocaleString()}</div>
      </div>`;
    return li;
  }

  function escapeHtml(s){
    return (s||"").replace(/[&<>"']/g, (m) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
  }

  // Search & filter support
  document.addEventListener("DOMContentLoaded", () => {
    const search = document.getElementById("search");
    const filter = document.getElementById("filter");
    if(search) search.addEventListener("input", doFilter);
    if(filter) filter.addEventListener("change", doFilter);
  });

  function doFilter(){
    const q = (document.getElementById("search")?.value || "").toLowerCase();
    const f = (document.getElementById("filter")?.value || "all");
    const list = document.querySelectorAll("#todoList li");
    list.forEach(li => {
      const title = li.querySelector(".title")?.textContent?.toLowerCase() || "";
      const meta = li.querySelector(".meta")?.textContent?.toLowerCase() || "";
      const done = li.classList.contains("done");
      let visible = true;
      if(q && !(title.includes(q) || meta.includes(q))) visible = false;
      if(f === "done" && !done) visible = false;
      if(f === "undone" && done) visible = false;
      if(f === "new") {
        // we'll show all but sort visually by moving newer to top (simple: already server sorted)
      }
      li.style.display = visible ? "" : "none";
    })
  }
})();
