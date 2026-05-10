from django.shortcuts import redirect, render
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import CIO, Join_CIO, Membership, Profile, Message, Event
from .forms import CIOForm, ProfileForm, EventForm
from django.shortcuts import render, redirect
from django.core.files.storage import default_storage
from django.views.decorators.http import require_POST
from .forms import FileUploadForm
from .models import FileUpload
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from functools import wraps

def users_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if is_user_admin(request.user):
            return redirect('user_admin_list')
        return view_func(request, *args, **kwargs)
    return wrapper

def login_view(request):
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('/login/')

@login_required
@users_only
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    memberships = Membership.objects.filter(profile=profile)

    context = {
        "profile": profile,
        "memberships": memberships,
    }
    return render(request, "accounts/profile.html", context)

@login_required
@users_only
def cio_list(request):
    cios = CIO.objects.all().order_by("name")
   

    return render(request, "accounts/cio_list.html", {
        "cios": cios
    })

@login_required
@users_only
def cio_add(request):
    form = CIOForm()

    if request.method == "POST":
        form = CIOForm(request.POST, request.FILES)

        if form.is_valid():
            cio = form.save()
            
            Membership.objects.create(
                profile=request.user.profile,
                cio=cio,
                role="exec"
            )

            return redirect("cio_list")

    return render(request, "accounts/cio_add.html", {
        "form": form
    })

@login_required
@users_only
def cio_detail(request, cio_id):
    cio = get_object_or_404(CIO, id=cio_id)
    user_role = None
    app_status = None

    if request.user.is_authenticated:
        profile = request.user.profile
        membership = Membership.objects.filter(
            profile=profile,
            cio=cio
        ).first()
        app_status = Join_CIO.objects.filter(
            profile=profile,
            cio=cio
        ).first()

        if membership and membership.role in ["member", "exec"]:
            user_role = membership.role
            return redirect("cio_dashboard", cio_id=cio_id)
        else:
            user_role = "regular"

        if request.method == "POST" and request.POST.get("action") == "join":
            if not app_status or app_status.status == 'rejected':
                if app_status:
                    app_status.delete()
                Join_CIO.objects.create(
                    profile=profile,
                    cio=cio
                )
            return redirect("cio_detail", cio_id=cio_id)

    return render(request, "accounts/cio_detail.html", {
        "cio": cio,
        "user_role": user_role,
        "app_status": app_status
    })

@login_required
@users_only
def applications(request, cio_id):
    cio = get_object_or_404(CIO, id=cio_id)
    profile = request.user.profile
    membership = Membership.objects.filter(profile=profile, cio=cio).first()

    if not membership:
        return redirect("cio_detail", cio_id=cio_id)
    if membership.role != "exec":
        return redirect("cio_dashboard", cio_id=cio_id)

    if request.method == "POST":
        app_id = request.POST.get("app_id")
        action = request.POST.get("action")
        application = get_object_or_404(Join_CIO, id=app_id, cio=cio)

        if action == "approve":
            application.status = "approved"
            application.save()
            m, created = Membership.objects.get_or_create(
                profile=application.profile,
                cio=cio,
                defaults={"role":"member"}
            )
            if not created:
                m.role = "member"
                m.save()
                
        elif action == "reject":
            application.status = "rejected"
            application.save()

        return redirect("applications", cio_id=cio_id)

    applications = Join_CIO.objects.filter(cio=cio, status='pending').order_by("-created_at")
   
    return render(request, "accounts/applications.html", {
        "cio": cio,
        "applications": applications
    })


@login_required
@users_only
def cio_dashboard(request, cio_id):
    cio = get_object_or_404(CIO, id=cio_id)

    user_role = None
    members = []
    if request.user.is_authenticated:
        membership = Membership.objects.filter(
            profile=request.user.profile,
            cio=cio
        ).first()
        
        if membership:
            user_role = membership.role

    if not membership or membership.role == "regular":
       return redirect("cio_detail", cio_id=cio_id)  
  
    members = Membership.objects.filter(cio=cio).exclude(profile=request.user.profile)
  
    return render(request, "accounts/cio_dashboard.html", {
        "cio": cio,
        "user_role": user_role,
        "members": members
    })

@login_required
@users_only
# File upload view for S3 testing
def file_upload_view(request):
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('file_upload')
    else:
        form = FileUploadForm()
    files = FileUpload.objects.order_by('-uploaded_at')[:5]
    return render(request, 'accounts/file_upload.html', {'form': form, 'files': files})


@require_POST
@users_only
def file_upload_delete_view(request, file_id):
    file_obj = get_object_or_404(FileUpload, id=file_id)
    file_name = file_obj.file.name if file_obj.file else ""
    file_obj.delete()
    if file_name:
        default_storage.delete(file_name)
    return redirect('file_upload')

@login_required
@users_only
def edit_cio(request, cio_id):
    cio = get_object_or_404(CIO, id=cio_id)
    profile = request.user.profile
    membership = Membership.objects.filter(profile=profile, cio=cio).first()

    if not membership or membership.role != "exec":
        return redirect("cio_dashboard", cio_id=cio_id)

    if request.method == "POST":
        form = CIOForm(request.POST, request.FILES, instance=cio)
        if form.is_valid():
            form.save()
            return redirect("cio_dashboard", cio_id=cio_id)
    else:
        form = CIOForm(instance=cio)

    return render(request, "accounts/cio_edit.html", {"form": form, "cio": cio})


@login_required
@users_only
def create_event(request, cio_id):
    cio = get_object_or_404(CIO, id=cio_id)
    profile = request.user.profile
    membership = Membership.objects.filter(profile=profile, cio=cio).first()

    if not membership or membership.role != "exec":
        return redirect("cio_dashboard", cio_id=cio_id)

    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.cio = cio
            event.created_by = profile
            event.is_private = request.POST.get("is_private") == 'true'
            event.save()
            return redirect("cio_dashboard", cio_id=cio_id)
    else:
        form = EventForm()

    return render(request, "accounts/create_event.html", {"form": form, "cio": cio})


@login_required
@users_only
def all_events(request):
    from django.utils import timezone
    events = Event.objects.filter(date__gte=timezone.now(), is_private=False).order_by("date").select_related("cio")
    return render(request, "accounts/all_events.html", {"events": events})


@login_required
@users_only
def my_events(request):
    from django.utils import timezone
    profile = request.user.profile
    member_cio_ids = Membership.objects.filter(profile=profile).values_list("cio_id", flat=True)
    events = Event.objects.filter(cio_id__in=member_cio_ids, date__gte=timezone.now()).order_by("date").select_related("cio")
    return render(request, "accounts/my_events.html", {"events": events})


@login_required
@users_only
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)

    return render(request, "accounts/edit_profile.html", {"form": form, "profile": profile})

@login_required
@users_only
def member_profile(request, member_id):
    member = get_object_or_404(Profile, id=member_id)
    
    context = {
        "member": member,
    }
    return render(request, "accounts/member_profile.html", context)

@login_required
@users_only
def inbox(request):
    user_profile = request.user.profile
    conversations = []

    sent_to = Message.objects.filter(sender=user_profile).values('receiver').distinct()
    received_from = Message.objects.filter(receiver=user_profile).values('sender').distinct()

    conversation_profiles = set()

    for msg in sent_to:
        conversation_profiles.add(msg['receiver'])

    for msg in received_from:
        conversation_profiles.add(msg['sender'])

    for profile_id in conversation_profiles:
        profile = Profile.objects.get(id=profile_id)

        last_message = Message.objects.filter(
            Q(sender=user_profile, receiver=profile) |
            Q(sender=profile, receiver=user_profile)
        ).order_by('-created_at').first()

        unread_count = Message.objects.filter(
            sender=profile,
            receiver=user_profile,
            is_read=False
        ).count()

        conversations.append({
            'profile': profile,
            'last_message': last_message,
            'unread_count': unread_count
        })

    conversations.sort(
        key=lambda x: x['last_message'].created_at if x['last_message'] else None,
        reverse=True
    )

    other_members = Profile.objects.exclude(id=user_profile.id).order_by('user__username')
    # other_members = Profile.objects.all()

    total_unread = Message.objects.filter(receiver=user_profile, is_read=False).count()
    total_read = Message.objects.filter(receiver=user_profile, is_read=True).count()

    context = {
        "conversations": conversations,
        "other_members": other_members,
        "cios": CIO.objects.all().order_by("name"),
        "total_unread": total_unread,
        "total_read": total_read,
    }

    return render(request, "accounts/inbox.html", context)


@login_required
@users_only
def conversation(request, recipient_id):
    """Display full conversation history with a specific user"""
    recipient = get_object_or_404(Profile, id=recipient_id)
    sender = request.user.profile
    
    # Prevent user from messaging themselves
    if sender.id == recipient.id:
        return redirect("inbox")
    
    # Get all messages in this conversation
    messages = Message.objects.filter(
        Q(sender=sender, receiver=recipient) |
        Q(sender=recipient, receiver=sender)
    ).order_by('created_at')
    
    # Mark messages from recipient as read
    unread_messages = messages.filter(sender=recipient, receiver=sender, is_read=False)
    unread_messages.update(is_read=True)
    
    # Handle form submission (new message)
    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        
        if content:
            Message.objects.create(
                sender=sender,
                receiver=recipient,
                content=content
            )
        
        return redirect("conversation", recipient_id=recipient.id)
    
    # Refresh messages after potential update
    messages = Message.objects.filter(
        Q(sender=sender, receiver=recipient) |
        Q(sender=recipient, receiver=sender)
    ).order_by('created_at')
    
    context = {
        "recipient": recipient,
        "messages": messages,
    }
    return render(request, "accounts/conversation.html", context)


@login_required
@users_only
def send_message(request, recipient_id):
    """Redirect to conversation view"""
    return redirect("conversation", recipient_id=recipient_id)

@login_required
@users_only
def message_cio(request, cio_id):
    cio = get_object_or_404(CIO, id=cio_id)
    sender = request.user.profile

    exec_memberships = Membership.objects.filter(cio=cio, role="exec").exclude(profile=sender)
    # exec_memberships = Membership.objects.filter(cio=cio, role="exec")

    if request.method == "POST":
        content = request.POST.get("content", "").strip()

        if content:
            for membership in exec_memberships:
                Message.objects.create(
                    sender=sender,
                    receiver=membership.profile,
                    content=f"[Message to {cio.name}] {content}"
                )

            return redirect("inbox")

    context = {
        "cio": cio,
        "exec_memberships": exec_memberships,
    }
    return render(request, "accounts/message_cio.html", context)


@login_required
@users_only
def documents_view(request):
    files = FileUpload.objects.order_by('-uploaded_at')
    return render(request, 'accounts/documents.html', {
        'files': files
    })


# simple permission check
def is_user_admin(user):
    return hasattr(user, 'profile') and user.profile.role == 'user_admin'

# list users + roles
def user_list(request):
    if not is_user_admin(request.user):
        raise PermissionDenied
    
    memberships = Membership.objects.select_related('profile__user', 'cio')

    return render(request, 'accounts/user_admin_list.html', {
        'memberships': memberships
    })

def update_membership_role(request, membership_id):
    if not is_user_admin(request.user):
        raise PermissionDenied
    
    membership = get_object_or_404(Membership, id=membership_id)
    
    if request.method == "POST":
        new_role = request.POST.get("role")
        
        # validate role
        valid_roles = ['regular', 'member', 'exec']

        if new_role not in valid_roles:
            messages.error(request, "Invalid role")
            return redirect('user_list')
        
        membership.role = new_role
        membership.save()

        messages.success(request, "Membership Role updated")
    
    return redirect('user_list')
