(() => {
  'use strict';
  const {items,dims} = window.portolagoLibrary;
  const root = document.getElementById('appendix');
  const one = (selector,within=root) => within.querySelector(selector);
  const get = id => one('#r-'+id);
  const all = selector => Array.from(root.querySelectorAll(selector));
  const el = (tag, cls='', txt='') => {
    const node=document.createElement(tag);
    if(cls)node.className=cls;
    if(txt)node.textContent=txt;
    return node;
  };
  const norm = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[’'\u2018]/g,'').replace(/[-.,/&]+/g,' ').replace(/\s+/g,' ').trim();
  const vocab = items.map(a=>norm([a.title,a.note,a.credit,a.group,a.type,a.year,a.tags,(a.links||[]).map(x=>x.label).join(' '),a.url?new URL(a.url).hostname:''].join(' ')));
  const groups = ['Market photographs','Around Lakki','Historical plates','Published views','KAAF survey','Clocks & war','Maps & data','Book plates','Documents','Research papers'];
  const gallery = items.filter(a=>a.src);
  const menu=get('select'), query=get('query'), results=get('results'), viewer=get('view'), pager=get('page');
  const size=12;
  let page=0, mode='catalogue', pictures=[], index=0, enlarged=false, selected=0, closeup=false;
  const external=(url,text,cls='')=>{
    const a=el('a',cls,text);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;
  };
  const byline=a=>[a.credit,a.year].filter(Boolean).join(' · ');
  function chooseOptions() {
    const set=mode==='gallery'?gallery:items;
    menu.replaceChildren(new Option('All collections',''));
    for(const key of groups) {
      const count=set.filter(a=>a.group===key).length;
      if(count)menu.add(new Option(key+' ('+count+')',key));
    }
  }
  function filter() {
    const terms=norm(query.value).split(' ').filter(Boolean);
    return items.filter((a,i)=>(mode==='catalogue'||a.src)&&(!menu.value||menu.value===a.group)&&terms.every(t=>vocab[i].includes(t)));
  }
  function thumb(a) {
    const card=el('div','r-card');
    const link=el('a','r-thumb'+(a.group==='Historical plates'?' r-plate':''));
    link.href=a.src;
    link.setAttribute('aria-label','Enlarge '+a.title);
    const img=el('img');
    img.loading='lazy';img.alt=a.title;img.decoding='async';img.src=a.src;
    link.append(img);
    link.onclick=e=>{
      if(!viewer.showModal||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
      e.preventDefault();display(pictures.indexOf(a));
    };
    card.append(link,el('div','r-key',a.type+(a.year?'   ·   '+a.year:'')),el('h3','',a.title),el('div','r-small',a.credit));
    if(a.url)card.append(external(a.url,'Publication','r-citation'));
    return card;
  }
  function entry(a) {
    const line=el('div','r-line'), where=el('div','r-where'), info=el('div','r-description'), actions=el('div','r-links');
    where.append(el('div','r-key',a.type),el('div','r-small',byline(a)));
    const title=el('h3');title.append(external(a.url,a.title));
    info.append(title,el('p','',a.note));
    const related=a.links||[];
    const isBook=a.group==='Book plates';
    const primary=({'Bibliographic citation':'Related drawing','Photograph':'Open photograph','Exhibition photograph':'Open photograph','Design diagram':'Open diagram','Survey sheet':'Open sheet','Street View':'Street View','Drawing':'Open drawing','Gallery':'Open gallery','Film':'Open film','Map':'Open map','Paper':'Read paper','Catalogue lead':'View listing','Architects’ proposal':'CICLOS','Satellite data':'GeoTIFF','Aerial photograph':'Open photograph'})[a.type]||'Open source';
    if(!isBook)actions.append(external(a.url,primary));
    if(a.source&&a.source!==a.url)actions.append(external(a.source,'Publisher'));
    if(related.length>0){
      const refs=el('div','r-sublinks');
      for(const r of related)refs.append(external(r.url,r.label));
      info.append(refs);
    }
    if(isBook)actions.append(el('span','r-small','PDF · 294 MB'));
    line.append(where,info,actions);
    return line;
  }
  function show(scroll=false) {
    const list=filter(), n=list.length, pages=Math.ceil(n/size);
    page=Math.max(0,Math.min(pages-1,page));
    const offset=page*size;
    const part=list.slice(offset,offset+size);
    pictures=list.filter(a=>a.src);
    const out=document.createDocumentFragment(), local=part.filter(a=>a.src), links=part.filter(a=>!a.src);
    if(local.length){
      const grid=el('div','r-grid');
      for(const a of local)grid.append(thumb(a));
      out.append(grid);
    }
    if(links.length) {
      if(local.length)out.append(el('div','r-key r-elsewhere','At the original sources'));
      for(const a of links)out.append(entry(a));
    }
    if(!n){
      const p=el('div','r-empty');p.append(el('h3','','No matching records'),el('p','','Try a shorter search or another collection.'));
      out.append(p);
    }
    results.replaceChildren(out);
    get('count').textContent=n?(offset+1)+'–'+Math.min(n,offset+size)+' of '+n+(mode==='gallery'?(n===1?' image':' images'):(n===1?' record':' records')):'0 records';
    get('reset').hidden=!(query.value||menu.value);
    get('pages').hidden=pages<2;
    pager.replaceChildren(...Array.from({length:pages},(_,i)=>new Option(i+1,i)));
    pager.value=String(page);
    get('total').textContent='of '+pages;
    get('prev').disabled=page<=0;get('next').disabled=page+1>=pages;
    all('.r-topics button').forEach(b=>b.setAttribute('aria-pressed',String(norm(b.textContent)===norm(query.value))));
    if(scroll) {
      const target=one('.r-top');target.focus({preventScroll:true});one('.r-modes').scrollIntoView({behavior:'instant'});
    }
  }
  function selectMode(next){
    mode=next;page=0;query.value='';chooseOptions();
    for(const t of all('.r-topics button'))t.hidden=next==='gallery'&&!items.some((a,i)=>a.src&&vocab[i].includes(norm(t.textContent)));
    for(const b of all('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===next));
    get('browse').hidden=next==='measure';get('measure').hidden=next!=='measure';
    if(next!=='measure')show();
    else pick(selected,false);
  }
  for(const b of all('[data-mode]'))b.onclick=()=>selectMode(b.dataset.mode);
  const update=()=>{page=0;show()};
  menu.onchange=update;query.oninput=update;
  get('reset').onclick=()=>{query.value='';menu.value='';update();query.focus({preventScroll:true})};
  for(const b of all('.r-topics button'))b.onclick=()=>{
    menu.value='';query.value=b.getAttribute('aria-pressed')==='true'?'':b.textContent;update();
  };
  pager.onchange=()=>{page=Number(pager.value);show(true)};
  get('next').onclick=()=>{page++;show(true)};
  get('prev').onclick=()=>{page--;show(true)};
  const stage=get('stage');
  function zoom(on){
    enlarged=on;
    stage.classList.toggle('r-zoomed',on);
    get('zoom').textContent=on?'Fit image':'Zoom in';
    get('zoom').setAttribute('aria-pressed',String(on));
    if(on){stage.scrollLeft=(stage.scrollWidth-stage.clientWidth)/2;stage.scrollTop=(stage.scrollHeight-stage.clientHeight)/2}
    else stage.scrollTo(0,0);
  }
  function display(i){
    index=(i+pictures.length)%pictures.length;
    const a=pictures[index];const img=el('img');img.src=a.src;img.alt=a.title;
    stage.replaceChildren(img);zoom(false);
    get('position').textContent=(index+1)+' / '+pictures.length;
    get('by').textContent=byline(a);
    get('label').textContent=a.title;
    get('desc').textContent=a.note;
    get('full').href=a.src;get('ref').hidden=!a.url;
    if(a.url)get('ref').href=a.url;
    get('back').disabled=get('forward').disabled=pictures.length<2;
    if(!viewer.open){document.getElementById('movie').pause();viewer.showModal();get('close').focus({preventScroll:true})}
  }
  get('zoom').onclick=()=>zoom(!enlarged);
  get('back').onclick=()=>display(index-1);get('forward').onclick=()=>display(index+1);
  get('close').onclick=()=>viewer.close();
  viewer.addEventListener('close',()=>stage.replaceChildren());
  viewer.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey)return;
    if(e.key==='Escape'){e.preventDefault();viewer.close();return}
    if(['ArrowLeft','ArrowRight'].includes(e.key)&&!enlarged){
      e.preventDefault();display(index+(e.key==='ArrowLeft'?-1:1));
    }
  });
  let start;
  stage.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true});
  stage.addEventListener('touchend',e=>{
    if(enlarged||!start||e.changedTouches.length!==1||window.visualViewport?.scale>1)return;
    const dx=e.changedTouches[0].clientX-start.clientX,dy=e.changedTouches[0].clientY-start.clientY;start=null;
    if(Math.abs(dx)>Math.max(58,2*Math.abs(dy)))display(index+(dx<0?1:-1));
  },{passive:true});
  const val=d=>d.reading+(d.status==='Uncertain'?'':' m');
  dims.forEach((d,i)=>{
    const b=el('button','r-dim');
    b.append(el('span','',d.feature),el('span','',d.reading));
    if(d.status!=='Clear')b.firstChild.append(el('small','',d.status));
    b.onclick=()=>pick(i,closeup);get('dims').append(b);
  });
  function pick(i,focus){
    selected=i;closeup=focus;
    const d=dims[i], paper=one('.r-paper');
    const x=d.x/1664, y=d.y/1358, s=focus?4:1;
    const dx=Math.min(0,Math.max(1-s,.5-x*s)),dy=Math.min(0,Math.max(1-s,.5-y*s));
    get('paper').style.transform='translate('+(100*dx)+'%,'+(100*dy)+'%) scale('+s+')';
    const mark=one('.r-point');
    mark.style.left=100*(dx+s*x)+'%';mark.style.top=100*(dy+s*y)+'%';
    paper.classList.toggle('r-macro',focus);
    get('selected').textContent=d.feature+' · '+val(d)+(d.status==='Clear'?'':' · '+d.status.toLowerCase());
    get('focus').textContent=focus?'Whole plan':'Enlarge detail';
    get('focus').setAttribute('aria-pressed',String(focus));
    all('.r-dim').forEach((b,n)=>b.setAttribute('aria-pressed',String(i===n)));
  }
  get('focus').onclick=()=>pick(selected,!closeup);
  root.addEventListener('keydown',e=>e.stopPropagation());
  for(const a of document.querySelectorAll('[data-archive]'))a.addEventListener('click',()=>{
    selectMode(a.dataset.archive);if(a.dataset.collection){menu.value=a.dataset.collection;update()}
  });
  selectMode('catalogue');one('.r-ui').hidden=false;
  if(location.hash==='#appendix'){
    // The gallery acquires its height after the initial fragment navigation.
    const beforeInput=new AbortController();
    const end=()=>beforeInput.abort();
    for(const e of ['keydown','pointerdown','wheel','touchstart'])window.addEventListener(e,end,{once:true,passive:true,signal:beforeInput.signal});
    const align=()=>{if(location.hash==='#appendix'&&!beforeInput.signal.aborted)root.scrollIntoView({block:'start',behavior:'instant'})};
    align();
    window.addEventListener('load',async()=>{
      await document.fonts.ready;
      requestAnimationFrame(()=>{align();end()});
    },{once:true});
  }
})();
