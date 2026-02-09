"""Video transcript summarization using LLM."""
from typing import Optional, Dict
from llm.selector import get_llm


def summarize_transcript(transcript_text: str, video_title: Optional[str] = None, 
                        channel_name: Optional[str] = None) -> Optional[str]:
    """
    Generate a summary of a video transcript using the configured LLM.
    
    Args:
        transcript_text: The transcript text to summarize
        video_title: Optional video title for context
        channel_name: Optional channel name for context
    
    Returns:
        Summary text or None if LLM is not configured
    """
    llm = get_llm()
    if not llm:
        return None
    
    # Build context
    context_parts = []
    if channel_name:
        context_parts.append(f"Channel: {channel_name}")
    if video_title:
        context_parts.append(f"Video Title: {video_title}")
    
    context = "\n".join(context_parts) if context_parts else "YouTube video"
    
    system_prompt = """You are an expert at analyzing and summarizing video transcripts. 
Create a concise, informative summary that captures the main points, key insights, and important details.
Focus on actionable information and key takeaways."""
    
    user_prompt = f"""Please summarize the following transcript from a {context}:

{transcript_text[:8000]}"""  # Limit to avoid token limits
    
    try:
        summary = llm.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=1000,
            temperature=0.7
        )
        return summary
    except Exception as e:
        print(f"Error generating summary: {e}")
        return None


def extract_topics(transcript_text: str, num_topics: int = 5) -> Optional[list]:
    """
    Extract main topics from a transcript.
    
    Args:
        transcript_text: The transcript text
        num_topics: Number of topics to extract
    
    Returns:
        List of topics or None if LLM is not configured
    """
    llm = get_llm()
    if not llm:
        return None
    
    system_prompt = "You are an expert at identifying key topics and themes in content."
    
    user_prompt = f"""Extract the {num_topics} main topics from this transcript. 
Return them as a simple numbered list, one topic per line:

{transcript_text[:6000]}"""
    
    try:
        response = llm.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=500,
            temperature=0.5
        )
        # Parse the response into a list
        topics = [line.strip() for line in response.split('\n') if line.strip() and any(c.isalnum() for c in line)]
        return topics[:num_topics]
    except Exception as e:
        print(f"Error extracting topics: {e}")
        return None
