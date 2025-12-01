from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings
from django.urls import reverse
from django.http import HttpResponse
from .models import Contact

# Create your views here.
def contact_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('f_name')
        last_name = request.POST.get('l_name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        try:
            Contact.objects.create(
              first_name=first_name,
              last_name=last_name,
              email=email,
              subject=subject,
              message=message
            )
            html_content = render_to_string('emails/contact.html',{
                'first_name':first_name,
                'last_name':last_name,
                'email':email,
                'subject':subject,
                'message':message
            })
            email = EmailMessage(
                subject=subject,
                body=html_content,
                from_email=settings.EMAIL_HOST_USER,
                to=['habeebettu@gmail.com']
            )
            email.content_subtype = 'html'
            email.send()
            messages.success(request, 'Thanks! Your message was sent successfully.')
        except Exception as e:
            messages.error(request, f'An error occurred while sending your message: {e}')
        # Use Post/Redirect/Get to avoid duplicate form submissions
        return redirect('contact')
    else:
        return render(request,'feedback/contact.html',{})