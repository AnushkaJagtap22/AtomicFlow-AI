from app.core.registry.skill_registry import get_global_registry
import structlog

logger = structlog.get_logger()

async def auto_discover_skills():
    registry = get_global_registry()
    from app.skills.vision.ocr_skill import OCRSkill
    from app.skills.vision.image_caption_skill import ImageCaptionSkill
    from app.skills.document.pdf_reader_skill import PDFReaderSkill
    from app.skills.document.slide_generator_skill import SlideGeneratorSkill
    from app.skills.audio.speech_to_text_skill import SpeechToTextSkill
    from app.skills.nlp.summarization_skill import SummarizationSkill
    from app.skills.nlp.translation_skill import TranslationSkill
    from app.skills.nlp.fact_checker_skill import FactCheckerSkill
    from app.skills.data.sql_query_gen_skill import SQLQueryGenSkill
    from app.skills.search.web_search_skill import WebSearchSkill
    from app.skills.code.code_gen_skill import CodeGenSkill
    from app.skills.communication.email_sender_skill import EmailSenderSkill
    skills = [OCRSkill(), ImageCaptionSkill(), PDFReaderSkill(), SlideGeneratorSkill(),
              SpeechToTextSkill(), SummarizationSkill(), TranslationSkill(),
              FactCheckerSkill(), SQLQueryGenSkill(), WebSearchSkill(), CodeGenSkill(), EmailSenderSkill()]
    for skill in skills:
        registry.register(skill)
    logger.info(f"Auto-discovered {len(skills)} atomic skills")
    return skills