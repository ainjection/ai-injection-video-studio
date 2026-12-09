// Paste into browser_evaluate while a Higgsfield gallery preview is OPEN (?preview=<id>)
// Returns the prompt, the MP4 url, and any reference images used.
() => {
  const blocks = [...document.querySelectorAll('div,p')].map(e => (e.innerText||'').trim());
  let prompt = blocks.filter(t => t.includes('FORMAT:') || t.includes('SUBJECT:') || t.length > 300)
                     .sort((a,b)=>b.length-a.length)[0] || '';
  prompt = prompt.replace(/^[\s\S]*?PROMPT\s*\n\s*Copy\s*\n/, '');
  const video = [...document.querySelectorAll('video')].map(v=>v.currentSrc||v.src).filter(Boolean)[0] || null;
  const refs = [...document.querySelectorAll('img')].map(i=>i.src)
    .filter(s => s.includes('d2ol7oe51mr4n9'))            // media-input CDN = reference images
    .map(s => { try { return decodeURIComponent(new URL(s).searchParams.get('url')||s); } catch(e){ return s; } });
  return {id: new URL(location.href).searchParams.get('preview'), prompt, video, refs: [...new Set(refs)]};
}
