from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.utils import timezone
import os

from .models import ParsedResumeData, ResumeAnalysisLog
from candidates.models import Resume
from .services import ResumeParserService, AIAnalysisService


@login_required
def upload_resume(request):
    if request.method == 'POST' and request.FILES.get('resume_file'):
        resume_file = request.FILES['resume_file']
        
        # Validate file type
        ext = os.path.splitext(resume_file.name)[1].lower()
        if ext not in ['.pdf', '.docx']:
            messages.error(request, 'Only PDF and DOCX files are allowed.')
            return redirect('resume_analysis:upload')
        
        # Validate file size (10MB max)
        if resume_file.size > 10 * 1024 * 1024:
            messages.error(request, 'File size must be under 10 MB.')
            return redirect('resume_analysis:upload')
        
        # Deactivate old resumes
        Resume.objects.filter(user=request.user, is_active=True).update(is_active=False)
        
        # Create resume record
        resume = Resume.objects.create(
            user=request.user,
            file=resume_file,
            original_filename=resume_file.name,
            file_type=ext.replace('.', ''),
            file_size=resume_file.size,
            extraction_status='pending',
        )
        
        # Create analysis log
        log = ResumeAnalysisLog.objects.create(
            user=request.user,
            resume=resume,
            status='started',
        )
        
        # Parse and analyze
        try:
            parser = ResumeParserService(resume)
            extracted_text = parser.extract_text()
            resume.extracted_text = extracted_text
            resume.extraction_status = 'completed'
            resume.save()
            
            # AI Analysis
            ai_service = AIAnalysisService(resume)
            parsed_data = ai_service.analyze()
            
            log.status = 'completed'
            log.save()
            
            # Update candidate profile
            from candidates.models import CandidateProfile
            profile, created = CandidateProfile.objects.get_or_create(user=request.user)
            profile.resume_parsed = True
            profile.ai_analysis_completed = True
            profile.save()
            
            messages.success(request, 'Resume uploaded and analyzed successfully!')
            return redirect('resume_analysis:result', resume_id=resume.id)
            
        except Exception as e:
            resume.extraction_status = 'failed'
            resume.extraction_error = str(e)
            resume.save()
            log.status = 'failed'
            log.error_message = str(e)
            log.save()
            messages.error(request, f'Error processing resume: {str(e)}')
            return redirect('resume_analysis:upload')
    
    # GET - show upload form
    recent_resumes = Resume.objects.filter(user=request.user, is_active=True)[:5]
    return render(request, 'resume_analysis/upload.html', {'recent_resumes': recent_resumes})


@login_required
def analysis_result(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    try:
        parsed_data = ParsedResumeData.objects.get(resume=resume)
    except ParsedResumeData.DoesNotExist:
        parsed_data = None
    
    return render(request, 'resume_analysis/result.html', {
        'resume': resume,
        'parsed_data': parsed_data,
    })


@login_required
def ai_analyze(request, resume_id):
    """Trigger AI analysis on an existing resume."""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    if not resume.extracted_text:
        messages.error(request, 'Resume text not extracted yet.')
        return redirect('resume_analysis:result', resume_id=resume.id)
    
    try:
        ai_service = AIAnalysisService(resume)
        parsed_data = ai_service.analyze()
        
        from candidates.models import CandidateProfile
        profile, created = CandidateProfile.objects.get_or_create(user=request.user)
        profile.ai_analysis_completed = True
        profile.save()
        
        messages.success(request, 'AI analysis completed successfully!')
    except Exception as e:
        messages.error(request, f'AI analysis failed: {str(e)}')
    
    return redirect('resume_analysis:result', resume_id=resume.id)