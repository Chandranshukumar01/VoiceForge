"""
Export Service
Helper functions for generating transcript exports (PDF, SRT, VTT, TXT)
"""

from fpdf import FPDF
from typing import List, Dict, Any
import io


class ExportService:
    @staticmethod
    def to_txt(transcript: Dict[str, Any]) -> str:
        """Export as plain text"""
        text = transcript.get("text", "")
        
        # improved structure
        output = []
        output.append(f"Transcript ID: {transcript.get('id', 'N/A')}")
        output.append(f"Date: {transcript.get('created_at', 'Unknown')}")
        output.append("-" * 40)
        output.append(text)
        
        return "\n".join(output)

    @staticmethod
    def to_srt(transcript: Dict[str, Any]) -> str:
        """Export as SRT (SubRip Subtitle)"""
        segments = transcript.get("segments") or []
        if not segments:
            # Fallback to word timestamps if segments missing
            words = transcript.get("words", [])
            if words:
                segments = ExportService._construct_segments_from_words(words)
            
        if not segments:
            return "" # Cannot generate SRT without timing
            
        srt_lines = []
        for i, segment in enumerate(segments, 1):
            start = ExportService._format_timestamp(segment.get("start_time", 0))
            end = ExportService._format_timestamp(segment.get("end_time", 0))
            text = segment.get("text", "").strip()
            
            srt_lines.append(str(i))
            srt_lines.append(f"{start} --> {end}")
            srt_lines.append(text)
            srt_lines.append("")
            
        return "\n".join(srt_lines)

    @staticmethod
    def _construct_segments_from_words(words: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Construct segments from word-level timestamps
        Groups words into ~5-7 second segments with pause detection
        """
        if not words:
            return []
        
        segments = []
        current_segment = {
            "words": [],
            "start_time": words[0].get("start_time", words[0].get("start", 0)),
            "text": ""
        }
        
        PAUSE_THRESHOLD = 1.0  # 1 second pause triggers new segment
        MAX_SEGMENT_DURATION = 7.0  # Max 7 seconds per segment
        MIN_SEGMENT_DURATION = 3.0  # Min 3 seconds per segment
        
        for i, word in enumerate(words):
            word_start = word.get("start_time", word.get("start", 0))
            word_end = word.get("end_time", word.get("end", 0))
            word_text = word.get("word", word.get("text", ""))
            
            # Check for pause (if not first word)
            if current_segment["words"]:
                last_word_end = current_segment["words"][-1].get("end_time", 
                    current_segment["words"][-1].get("end", 0))
                pause_duration = word_start - last_word_end
                
                # Conditions to start new segment:
                # 1. Long pause detected
                # 2. Segment getting too long
                current_duration = word_end - current_segment["start_time"]
                
                if (pause_duration >= PAUSE_THRESHOLD and current_duration >= MIN_SEGMENT_DURATION) or \
                   current_duration >= MAX_SEGMENT_DURATION:
                    # Finalize current segment
                    current_segment["end_time"] = last_word_end
                    current_segment["text"] = " ".join([w.get("word", w.get("text", "")) 
                                                        for w in current_segment["words"]])
                    segments.append(current_segment)
                    
                    # Start new segment
                    current_segment = {
                        "words": [],
                        "start_time": word_start,
                        "text": ""
                    }
            
            current_segment["words"].append(word)
        
        # Don't forget the last segment
        if current_segment["words"]:
            last_word = current_segment["words"][-1]
            current_segment["end_time"] = last_word.get("end_time", last_word.get("end", 0))
            current_segment["text"] = " ".join([w.get("word", w.get("text", "")) 
                                                for w in current_segment["words"]])
            segments.append(current_segment)
        
        return segments

    @staticmethod
    def to_vtt(transcript: Dict[str, Any]) -> str:
        """Export as WebVTT"""
        srt = ExportService.to_srt(transcript)
        return "WEBVTT\n\n" + srt.replace(",", ".")

    @staticmethod
    def to_pdf(transcript: Dict[str, Any]) -> bytes:
        """Export as PDF"""
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("helvetica", size=12)
        
        # Header
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, f"Transcript Report", new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(10)
        
        # Metadata
        pdf.set_font("helvetica", "B", 10)
        pdf.cell(40, 10, f"Date: {transcript.get('created_at', 'Unknown')}")
        pdf.ln(5)
        pdf.cell(40, 10, f"Duration: {transcript.get('duration', 0)}s")
        pdf.ln(10)
        
        # Content
        pdf.set_font("helvetica", size=11)
        
        segments = transcript.get("segments") or []
        if segments:
            for seg in segments:
                speaker = seg.get("speaker", "Unknown")
                text = seg.get("text", "").strip()
                if not text: continue
                
                # Highlight speaker
                pdf.set_font("helvetica", "B", 10)
                pdf.set_text_color(100, 100, 100)
                pdf.cell(0, 6, f"[{speaker}]", new_x="LMARGIN", new_y="NEXT")
                
                # Segment text
                pdf.set_font("helvetica", size=11)
                pdf.set_text_color(0, 0, 0)
                pdf.multi_cell(0, 8, text)
                pdf.ln(2)
        else:
            text = transcript.get("text", "")
            pdf.multi_cell(0, 8, text)
        
        # NLP Analysis if available
        sentiment = transcript.get("sentiment")
        if sentiment:
            pdf.ln(10)
            pdf.set_font("helvetica", "B", 12)
            pdf.cell(0, 10, "Analysis", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("helvetica", size=10)
            pdf.cell(0, 8, f"Sentiment: Polarity {sentiment.get('polarity')}, Subjectivity {sentiment.get('subjectivity')}", new_x="LMARGIN", new_y="NEXT")
        
        return bytes(pdf.output())

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        """Format seconds to HH:MM:SS,mmm"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
