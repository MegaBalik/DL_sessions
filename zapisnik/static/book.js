(() => {
  "use strict";
  const one = (selector, root=document) => root.querySelector(selector);
  const all = (selector, root=document) => [...root.querySelectorAll(selector)];
  const toggle = one(".nav-toggle");
  if (toggle) {
    const nav = one("#main-nav");
    const close = () => toggle.setAttribute("aria-expanded", "false");
    toggle.closest("header").classList.add("has-menu");
    toggle.addEventListener("click", () => {
      toggle.setAttribute("aria-expanded", String(toggle.getAttribute("aria-expanded") !== "true"));
    });
    const outside = event => {
      if (!toggle.contains(event.target) && !nav.contains(event.target)) close();
    };
    document.addEventListener("click", outside);
    document.addEventListener("focusin", outside);
    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        close();
        toggle.focus();
      }
    });
    window.matchMedia("(max-width:680px)").addEventListener("change", close);
    window.addEventListener("pagehide", close);
  }
  const cents = value => Math.round(Number(value || 0)*100);
  const money = n => new Intl.NumberFormat(document.documentElement.lang,
    {style:"currency",currency:"CZK",minimumFractionDigits:0,maximumFractionDigits:2}).format(n/100);
  const connection = () => { one("#offline").hidden = navigator.onLine; };
  window.addEventListener("online",connection);
  window.addEventListener("offline",connection);
  connection();
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(()=>{});
  window.addEventListener("pageshow",e=>{ if(e.persisted && navigator.onLine) location.reload(); });
  document.addEventListener("click", e=>{
    for(const menu of all(".menu[open]")) if(!menu.contains(e.target)) menu.open=false;
  });
  document.addEventListener("keydown",e=>{
    if(e.key==="Escape") all(".menu[open]").forEach(m=>{m.open=false;one("summary",m).focus();});
  });

  for (const input of all("input[type=password]")){
    const wrap=document.createElement("div"), eye=document.createElement("button");
    wrap.className="password";
    input.before(wrap);
    wrap.append(input,eye);
    eye.type="button";
    eye.className="eye";
    eye.innerHTML='<svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>';
    function show(on){
      input.type=on?"text":"password";
      eye.setAttribute("aria-pressed",on);
      eye.setAttribute("aria-label",on?gettext("Skrýt heslo"):gettext("Zobrazit heslo"));
    }
    show(false);
    eye.onclick=()=>show(input.type==="password");
  }

  const customer=one("#id_customer"), student=one("#id_student"), suggest=one("#suggest");
  function linkLabel(){
    if(customer) one("#linked").textContent=student.value ? gettext("Propojeno se studentem") :
      gettext("Vyberte studenta z nabídky, nebo napište zákazníka bez propojení.");
  }
  if(customer){
    function search(){
      let count=0;
      for(const b of all("button",suggest)){
        b.hidden=!b.dataset.name.toLocaleLowerCase().includes(customer.value.trim().toLocaleLowerCase());
        if(!b.hidden) count++;
      }
      suggest.hidden=!count;
    }
    customer.onfocus=search;
    customer.oninput=()=>{student.value=""; linkLabel(); search();};
    customer.onkeydown=e=>{
      if(e.key==="ArrowDown"){e.preventDefault();one("button:not([hidden])",suggest)?.focus();}
      if(e.key==="Escape") suggest.hidden=true;
    };
    for(const b of all("button",suggest)) b.onclick=()=>{
      student.value=b.dataset.id;
      customer.value=b.dataset.name;
      suggest.hidden=true;
      linkLabel();
      student.dispatchEvent(new Event("change",{bubbles:true}));
    };
    document.addEventListener("click",e=>{if(e.target!==customer) suggest.hidden=true;});
    customer.parentNode.onfocusout=e=>{if(!customer.parentNode.contains(e.relatedTarget))suggest.hidden=true;};
    linkLabel();
  }
  for(const item of all(".charge")){
    item.addEventListener("toggle",()=>{
      if(!item.open)return;
      for(const other of all(".charge[open]"))if(other!==item)other.open=false;
      const title=one("summary",item);
      if(title.getBoundingClientRect().top<0)title.scrollIntoView({block:"nearest"});
    });
  }

  const search=one(".search");
  if(search){
    const field=one("[type=search]",search),clear=one(".clear-search",search);
    const normalize=s=>s.normalize("NFD").replace(/\p{M}/gu,"").toLowerCase().trim();
    const people=all(".person").map(row=>[row,normalize(row.dataset.name)]);
    let timer;
    function filter(){
      clearTimeout(timer);
      const query=field.value.trim(),needle=normalize(query);
      function withQuery(url){
        const u=new URL(url,location.href);
        if(query)u.searchParams.set("q",query);else u.searchParams.delete("q");
        return u;
      }
      let visible=0;
      for(const [row,name] of people){
        row.hidden=!name.includes(needle);
        if(!row.hidden){
          row.href=withQuery(row.href);
          visible++;
        }
      }
      one("#empty-roster").hidden=visible>0;
      for(const a of all(".filters a,.primary a"))a.href=withQuery(a.href);
      const url=withQuery(location.href);
      url.hash="";
      history.replaceState(null,"",url);
      clear.hidden=!field.value;
    }
    clear.hidden=!field.value;
    field.addEventListener("input",()=>{
      clearTimeout(timer);
      clear.hidden=!field.value;
      if(field.value)timer=setTimeout(filter,180);else filter();
    });
    search.onsubmit=e=>{e.preventDefault();filter();field.focus();};
    clear.onclick=()=>{field.value="";filter();field.focus();};
  }

  const pay=one(".pay"),fund=one("#fund");
  const sources=fund?all("option[data-student]",fund):[];
  function refresh(){
    if(!pay)return;
    const cost=cents(one("#id_price")?.value ?? pay.dataset.cost);
    const sid=student?.value || pay.dataset.student;
    const box=one("#paid"),receipt=one("#receipt");
    const enabled=cost>0 && (!box || box.checked);
    if(box){
      box.disabled=cost<=0;
      if(box.disabled)box.checked=false;
    }
    one("#source").hidden=!enabled;
    const choice=fund.value;
    // Remove unsuitable options entirely, including from native mobile pickers.
    const available=sources.filter(opt=>sid && opt.dataset.student===sid && cents(opt.dataset.free)>=cost);
    for(const opt of sources)opt.remove();
    fund.append(...available);
    fund.value=choice;
    if(fund.selectedIndex<0)fund.value="";
    one("#chooser").hidden=!available.length;
    fund.disabled=!enabled || !available.length;
    fund.required=!fund.disabled;
    const day=one("#id_date")?.value || pay.dataset.date;
    receipt.disabled=!enabled || day===pay.dataset.today || (available.length && fund.value!=="new");
    one("#received").hidden=receipt.disabled;
  }
  if(pay){
    pay.closest("form").addEventListener("input",refresh);
    pay.closest("form").addEventListener("change",refresh);
    refresh();
  }

  if(one(".allocations")){
    const checks=all(".allocation input"),amount=one("#id_amount");
    const saveButton=one(".actions button",amount.form);
    function recalc(){
      const used=checks.reduce((n,box)=>n+(box.checked?cents(box.dataset.price):0),0);
      const free=cents(amount.value)-used;
      one("#used").textContent=money(used);
      one("#free").textContent=money(Math.abs(free));
      one("#balance-label").textContent=free<0?gettext("Překročeno o"):gettext("Zbývá přiřadit");
      one(".summary").classList.toggle("error",free<0);
      amount.setCustomValidity(free<0?gettext("Součet vybraných položek překračuje částku platby."):"");
      saveButton.disabled=free<0;
    }
    amount.form.addEventListener("input",recalc);
    if(one("#all")) one("#all").onclick=()=>{
      checks.forEach(box=>box.checked=true);
      recalc();
    };
    recalc();
  }

  // Local drafts are isolated by a random account scope and the editor path.
  const body=document.body.dataset, scope=body.user+":";
  const db=new Promise((resolve,reject)=>{
    const req=indexedDB.open("zapisnik-lektora-v1",1);
    req.onupgradeneeded=()=>req.result.createObjectStore("drafts");
    req.onsuccess=()=>resolve(req.result);
    req.onerror=()=>reject(req.error);
  });
  db.catch(()=>{});
  async function store(op){
    const conn=await db;
    return new Promise((resolve,reject)=>{
      const tx=conn.transaction("drafts","readwrite");
      const req=op(tx.objectStore("drafts"));
      tx.oncomplete=()=>resolve(req.result);
      tx.onabort=()=>reject(tx.error);
    });
  }
  const range=prefix=>IDBKeyRange.bound(prefix,prefix+"\uffff");
  if(body.clear) store(s=>s.delete(range(body.clear+":"))).catch(()=>{});
  if(body.saved) store(s=>s.delete(scope+body.saved)).catch(()=>{});
  one("[data-logout]")?.addEventListener("submit",async e=>{
    e.preventDefault();
    try{
      if(await store(s=>s.count(range(scope))) && !confirm(gettext("Odhlášení odstraní místní koncepty. Pokračovat?")))return;
      await store(s=>s.delete(range(scope)));
    }catch{}
    e.target.submit();
  });
  const form=one("[data-draft]");
  if(!form || !body.user)return;
  const key=scope+location.pathname,status=one("#status");
  const fields=[...form.elements].filter(el=>el.name && el.name!=="csrfmiddlewaretoken" &&
      !["password","file","submit"].includes(el.type));
  let timer,sending=false;
  function failed(){status.textContent=gettext("Koncept se nepodařilo uložit. Text si zkopírujte.");}
  async function save(){
    const values=Object.fromEntries(fields.map(el=>[el.name,el.type==="checkbox"?el.checked:el.value]));
    try{
      await store(s=>s.put(values,key));
      status.textContent=gettext("Koncept uložen v zařízení");
    }catch{failed();}
  }
  store(s=>s.get(key)).then(draft=>{
    if(!draft || one(".errorlist",form))return;
    one("#draft").hidden=false;
    one("#restore").onclick=()=>{
      for(const el of fields){
        if(!Object.hasOwn(draft,el.name))continue;
        if(el.type==="checkbox")el.checked=draft[el.name];
        else el.value=draft[el.name];
      }
      if(one("#id_new_category")?.value)one("#id_new_category").closest("details").open=true;
      linkLabel();refresh();
      if(fund && draft.source){fund.value=draft.source;refresh();}
      one("#draft").hidden=true;
      status.textContent=gettext("Koncept obnoven. Zkontrolujte údaje a uložte.");
    };
    one("#forget").onclick=async()=>{
      await store(s=>s.delete(key));
      one("#draft").hidden=true;
    };
  }).catch(()=>{status.textContent=gettext("Lokální úložiště není dostupné.");});
  form.addEventListener("input",()=>{clearTimeout(timer);timer=setTimeout(save,250);});
  form.addEventListener("change",()=>{clearTimeout(timer);void save();});
  form.addEventListener("submit",async e=>{
    e.preventDefault();
    if(sending)return;
    sending=true;
    clearTimeout(timer);
    await save();
    if(!navigator.onLine){sending=false;return;}
    form.submit();
  });
})();
