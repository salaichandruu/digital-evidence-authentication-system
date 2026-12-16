import React, { useEffect, useState } from "react";
import { Video } from "lucide-react";
import api from "../api/client";
import { EvidenceFile, ExtractedFrame, VideoAnalysis } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const VideoAnalysisPage: React.FC = () => {
  const [videos, setVideos] = useState<EvidenceFile[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [maxFrames, setMaxFrames] = useState(8);
  const [running, setRunning] = useState(false);
  const [analysis, setAnalysis] = useState<VideoAnalysis | null>(null);
  const [selectedFrame, setSelectedFrame] = useState<ExtractedFrame | null>(null);

  useEffect(() => {
    api.get("/evidence/?file_category=VIDEO").then((res) => {
      const list = res.data.results ?? res.data;
      setVideos(list);
      if (list.length > 0) setSelectedId(String(list[0].id));
    });
    api.get("/forensics/video-analysis/history/").then((res) => {
      const list = res.data.results ?? res.data;
      if (list.length > 0) {
        setAnalysis(list[0]);
        if (list[0].frames?.length > 0) setSelectedFrame(list[0].frames[0]);
      }
    });
  }, []);

  const runVideo = async () => {
    if (!selectedId) return;
    setRunning(true);
    try {
      const res = await api.post("/forensics/video-analysis/", {
        evidence_id: Number(selectedId),
        max_frames: maxFrames,
      });
      setAnalysis(res.data);
      if (res.data.frames?.length > 0) setSelectedFrame(res.data.frames[0]);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Video Forensic Analysis (OpenCV)</h1>
        <p className="text-xs text-slate-400 mt-0.5">Extracts keyframes separately without modifying original encrypted video evidence</p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 flex flex-wrap gap-4 items-end text-xs">
        <div className="flex-1 min-w-[240px]">
          <label className="block text-slate-300 mb-1.5 font-medium">Video Evidence</label>
          <select value={selectedId} onChange={(e) => setSelectedId(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            {videos.length === 0 && <option value="">No video evidence uploaded</option>}
            {videos.map((v) => <option key={v.id} value={v.id}>{v.evidence_id} — {v.original_filename}</option>)}
          </select>
        </div>
        <div className="w-36">
          <label className="block text-slate-300 mb-1.5 font-medium">Keyframes: {maxFrames}</label>
          <input type="range" min={2} max={16} value={maxFrames} onChange={(e) => setMaxFrames(Number(e.target.value))} className="w-full" />
        </div>
        <button onClick={runVideo} disabled={running || !selectedId} className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center gap-2">
          <Video className="h-4 w-4" /> {running ? "Extracting Frames..." : "Analyse Video"}
        </button>
      </div>

      {analysis && (
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-5">
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block">Resolution</span><span className="text-white font-bold">{analysis.width}x{analysis.height}</span></div>
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block">Duration</span><span className="text-white font-bold">{analysis.duration_seconds}s</span></div>
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block">FPS</span><span className="text-white font-bold">{analysis.fps}</span></div>
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block">Codec</span><span className="text-white font-bold">{analysis.codec}</span></div>
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block">Extracted</span><span className="text-cyan-400 font-bold">{analysis.extracted_frame_count} frames</span></div>
          </div>

          <p className="text-xs text-slate-300">{analysis.summary}</p>

          <div>
            <h3 className="text-xs font-semibold text-slate-300 mb-2">Extracted Keyframe Thumbnails (Click to Inspect)</h3>
            <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-8 gap-2">
              {analysis.frames.map((fr) => (
                <button
                  key={fr.id}
                  onClick={() => setSelectedFrame(fr)}
                  className={`rounded-lg overflow-hidden border text-left transition ${
                    selectedFrame?.id === fr.id ? "border-blue-500 ring-1 ring-blue-500" : "border-slate-800"
                  }`}
                >
                  <img src={fr.thumbnail_url} alt={`Frame ${fr.frame_number}`} className="w-full h-16 object-cover bg-black" />
                  <div className="p-1.5 bg-[#070B14] text-[10px] text-slate-300 font-mono">
                    #{fr.frame_number} ({fr.timestamp_seconds}s)
                  </div>
                </button>
              ))}
            </div>
          </div>

          {selectedFrame && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-slate-800">
              <div>
                <div className="text-xs text-slate-400 mb-2">Frame #{selectedFrame.frame_number} ({selectedFrame.timestamp_seconds}s)</div>
                <img src={selectedFrame.frame_image_url} alt="Selected frame" className="w-full h-60 object-contain bg-[#070B14] rounded-lg border border-slate-800" />
              </div>
              <div>
                <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
                  <span>Frame ELA (Mean={selectedFrame.mean_ela_error})</span>
                  <StatusBadge status={selectedFrame.cnn_label} />
                </div>
                {selectedFrame.ela_image_url && (
                  <img src={selectedFrame.ela_image_url} alt="Frame ELA" className="w-full h-60 object-contain bg-[#070B14] rounded-lg border border-slate-800" />
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
