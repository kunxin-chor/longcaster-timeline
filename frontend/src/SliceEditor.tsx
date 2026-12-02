import {useEffect, useRef, useState} from "react";

type Range = [number, number];

export function SliceEditor({url, frames, ranges, onClose, onSave}: {
  url: string; frames: number; ranges?: Range[]; onClose: () => void;
  onSave: (ranges: Range[]) => Promise<void>;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const [frame, setFrame] = useState(0);
  const [kept, setKept] = useState(ranges ?? [[0, frames]]);
  const [cuts, setCuts] = useState<number[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => { dialog.current?.showModal(); }, []);
  const boundaries = [...new Set([0, frames, ...kept.flat(), ...cuts])].sort((a,b) => a-b);
  const chunks: Range[] = boundaries.slice(1).map((end,i) => [boundaries[i],end]);
  const visible = ([start,end]: Range) => kept.some(([a,b]) => a <= start && end <= b);
  function seek(value: number) {
    const next = Math.max(0, Math.min(frames-1, Math.round(value)));
    setFrame(next);
    if (video.current) {
      video.current.pause();
      video.current.currentTime = (next + .5)/24;
    }
  }
  async function save() {
    setBusy(true);
    setError("");
    try {
      await onSave(chunks.filter(visible));
      onClose();
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(false);
    }
  }
  return <dialog ref={dialog} aria-label="Slice segment" onCancel={e=>{e.preventDefault();if(!busy)onClose();}}
    style={{width:"min(760px, 94vw)",maxHeight:"90vh",overflow:"auto",background:"#171a20",color:"#f4f4f5"}}>
    <h2>Slice segment</h2>
    <video ref={video} src={url} preload="metadata" style={{width:"100%",maxHeight:"45vh"}}/>
    <div>
      <button onClick={()=>seek(frame-1)}>Previous frame</button>
      <label>Frame <input type="number" min={0} max={frames-1} value={frame} onChange={e=>seek(Number(e.target.value))}/></label>
      <button onClick={()=>seek(frame+1)}>Next frame</button>
      <button disabled={busy || boundaries.includes(frame)} onClick={()=>setCuts([...cuts,frame])}>Split before frame</button>
    </div>
    <input aria-label="Slice timeline" type="range" min={0} max={frames-1} value={frame}
      style={{width:"100%"}} onChange={e=>seek(Number(e.target.value))}/>
    <p>Set start and end boundaries by splitting at their frame numbers. The end frame belongs to the next chunk.</p>
    <div style={{display:"flex",width:"100%"}} aria-label="Slice chunks">
      {chunks.map(([start,end])=><button key={start} style={{flex:end-start,opacity:visible([start,end])?1:.45}}
        onClick={()=>seek(start)} title={`Frames ${start}–${end-1}`}>{start}</button>)}
    </div>
    {chunks.map(chunk=><label key={chunk[0]} style={{display:"block"}}>
      <input type="checkbox" checked={visible(chunk)} disabled={busy}
        onChange={e=>setKept(chunks.filter(other=>other===chunk?e.target.checked:visible(other)))}/>
      Keep frames {chunk[0]}–{chunk[1]-1}
    </label>)}
    <p>Extending a truncated tail with Motion latent re-encodes the final kept chunk and uses Fresh audio.</p>
    {error&&<p role="alert">{error}</p>}
    <button disabled={busy} onClick={onClose}>Cancel</button>
    <button disabled={busy || !kept.length} onClick={()=>void save()}>Save slices</button>
  </dialog>;
}
