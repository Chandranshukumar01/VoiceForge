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
                pass # TODO: Construct segments from words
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
        text = transcript.get("text", "")
        # fpdf2 handles utf-8 much better now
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
