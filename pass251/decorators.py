from django.shortcuts import redirect
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib import messages
from threading import Thread

def unauthenticated_user_required(view_function):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('pass251:index')
        return view_function(request, *args, **kwargs)

    return wrapper

def login_required(view_function):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_staff:
                return redirect('pass251:staff_index')
            for tr in request.user.transactions.filter(notify=True):
                if tr.status == 'approved':
                    messages.add_message(request, messages.SUCCESS, f'Top-up request Approved! with amount {tr.amount} Birr and Txn ID {tr.tr_id}')
                elif tr.status == 'declined':
                    messages.add_message(request, messages.WARNING, f'Top-up request Declined! with amount {tr.amount} Birr and Txn ID {tr.tr_id}')
                tr.notify = False
                tr.save()

                
            return view_function(request, *args, **kwargs)
        else:
            return HttpResponseRedirect(f'/login/?next={request.path}')

    return wrapper

def staff_login_required(view_function):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_staff:
                return view_function(request, *args, **kwargs)
            
            return redirect('pass251:index')
        else:
            return HttpResponseRedirect(f'/login/?next={request.path}')

    return wrapper



def execute_in_background(function):
    def start_thread(*args, **kwargs):
        thread = Thread(target=function, args=args, kwargs=kwargs)
        thread.start()
    
    return start_thread



# def allowed_users(user_roles=[]):
#     def decorator(view_function):
#         def wrapper(request, *args, **kwargs):
#             if groups := request.user.groups.all():
#                 if any(group.name in user_roles for group in groups):
#                     return view_function(request, *args, **kwargs)
#                 return redirect(f"exam:{groups[0].name}_index")
#             elif request.user.is_superuser:
#                 return HttpResponseRedirect('/admin')
#             else:
#                 return HttpResponse("who are you?")

#         return wrapper

#     return decorator
