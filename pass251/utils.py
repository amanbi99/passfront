from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.core.mail import send_mail, EmailMessage
from .decorators import execute_in_background

def pagination_util(items, page_number=1, page_size=10, **kwargs):
    p = Paginator(items, page_size)

    try:
        page_obj = p.get_page(page_number)  # returns the desired page object
    except PageNotAnInteger:
        # if page_number is not an integer then assign the first page
        page_obj = p.page(1)
    except EmptyPage:
        # if page is empty then return last page
        page_obj = p.page(p.num_pages)
    return page_obj, tuple(p.page_range), p.num_pages  # tuple(p.page_range) b/c dj template wont iterate p.page_range


#@execute_in_background
def send_mail_util(subject, message, html_message, to_list):
    try:
        send_mail(
                subject=subject,
                message=message,
                html_message=html_message,
                from_email="Tech@pass251.com",
                recipient_list=to_list,
                fail_silently=True,

                )
    except Exception as e:
        pass

