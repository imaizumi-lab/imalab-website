document.documentElement.classList.add('js');

function initPublicationFilter() {
  const input=document.querySelector('[data-pub-filter]');
  if(!input || input.dataset.pubInitialized) return;
  input.dataset.pubInitialized='1';
  const groups=Array.from(document.querySelectorAll('[data-pub-group]')).map(group=>({
    year:group.dataset.pubGroup,
    group,
    items:Array.from(group.querySelectorAll('[data-pub-item]')).map(item=>({
      node:item,
      text:(group.dataset.pubGroup+' '+item.textContent).normalize('NFKC').toLocaleLowerCase()
    }))
  }));
  const jump=document.querySelector('.publication-jump');
  const jumpLinks=Array.from(document.querySelectorAll('[data-pub-jump]'));
  const count=document.querySelector('[data-count]');
  const empty=document.querySelector('[data-empty]');
  const total=groups.reduce((sum,g)=>sum+g.items.length,0);
  function filter(){
    const terms=input.value.normalize('NFKC').trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let matched=0;
    const visibleYears=new Set();
    for(const g of groups){
      let groupMatched=0;
      for(const item of g.items){
        const keep=terms.every(word=>item.text.includes(word));
        item.node.classList.toggle('hidden',!keep);
        if(keep) groupMatched++;
      }
      g.group.classList.toggle('hidden',!groupMatched);
      if(groupMatched) visibleYears.add(g.year);
      matched+=groupMatched;
    }
    for(const link of jumpLinks) link.classList.toggle('hidden',!visibleYears.has(link.dataset.pubJump));
    if(jump) jump.classList.toggle('hidden',matched===0);
    if(count) count.textContent=matched+'/'+total;
    if(empty) empty.classList.toggle('hidden',matched!==0);
  }
  input.addEventListener('input',filter);
  filter();
}
document.addEventListener('DOMContentLoaded',initPublicationFilter);
