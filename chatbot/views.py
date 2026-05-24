from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.conf import settings
import json

from accounts.decorators import login_required_custom
from .models import ChatSession, ChatMessage


SYSTEM_PROMPT = (
    "You are Trip Wallet's AI travel finance assistant. Help users with: "
    "travel budgeting strategies, expense categorization advice, group expense splitting tips, "
    "travel cost optimization, currency exchange guidance, and platform usage "
    "(logging expenses, checking balances, settling debts). "
    "Be practical, concise, and travel-enthusiastic. "
    "Always encourage fair and transparent expense sharing."
)


def _gemini_reply(history, user_message):
    """Call Gemini if API key configured; else return graceful fallback."""
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        return _fallback_reply(user_message)
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            system_instruction=SYSTEM_PROMPT,
        )
        chat_history = []
        for msg in history:
            chat_history.append({
                'role': 'user' if msg.role == 'user' else 'model',
                'parts': [msg.content],
            })
        chat = model.start_chat(history=chat_history)
        response = chat.send_message(user_message)
        return response.text
    except Exception as e:
        return _fallback_reply(user_message, error=str(e))


def _fallback_reply(user_message, error=None):
    msg_lower = user_message.lower()
    if 'budget' in msg_lower:
        return ("✈️ Travel budgeting tip: Allocate ~40% to accommodation, 25% to food, "
                "20% to transport, 10% to activities, and 5% as buffer. "
                "Track expenses daily to stay on course!")
    if 'split' in msg_lower or 'share' in msg_lower:
        return ("💡 For unequal expenses, use percentage splits or custom amounts. "
                "Equal split works for shared meals; custom is best when only some people use a service.")
    if 'settle' in msg_lower or 'debt' in msg_lower:
        return ("💰 Use Trip Wallet's 'Simplify Debts' feature to minimize the number of "
                "transactions. It nets balances so each person pays only once if possible.")
    if 'save' in msg_lower or 'cost' in msg_lower:
        return ("🌍 Cost-saving tips: book transport early, eat where locals eat, "
                "use public transit, share accommodation, and track every expense in real-time.")
    if 'currency' in msg_lower or 'exchange' in msg_lower:
        return ("💱 When traveling abroad, log expenses in the trip's base currency. "
                "Trip Wallet supports multi-currency conversion to keep totals accurate.")
    return ("✈️ I'm your Trip Wallet AI assistant! Ask me about budgeting, splitting expenses, "
            "settling debts, or saving money on your next trip.")


@login_required_custom
def chatbot_view(request):
    user = request.current_user
    session_id = request.GET.get('session_id')
    if session_id:
        session = get_object_or_404(ChatSession, pk=session_id, user=user)
    else:
        session = ChatSession.objects.filter(user=user).first()
        if not session:
            session = ChatSession.objects.create(user=user, title='New Chat')

    sessions = ChatSession.objects.filter(user=user)
    messages_qs = session.messages.all()

    return render(request, 'chatbot.html', {
        'session': session,
        'sessions': sessions,
        'messages': messages_qs,
    })


@login_required_custom
@require_POST
def chatbot_send(request):
    user = request.current_user
    try:
        data = json.loads(request.body) if request.body else request.POST
    except Exception:
        data = request.POST
    user_message = (data.get('message') or '').strip()
    session_id = data.get('session_id')
    if not user_message:
        return JsonResponse({'error': 'Empty message'}, status=400)

    if session_id:
        session = ChatSession.objects.get(pk=session_id, user=user)
    else:
        session = ChatSession.objects.create(user=user, title=user_message[:60])

    # Save user message
    ChatMessage.objects.create(session=session, role='user', content=user_message)

    # Get reply
    history = session.messages.all().order_by('created_at')
    reply = _gemini_reply(list(history)[:-1], user_message)

    # Save AI response
    ChatMessage.objects.create(session=session, role='ai', content=reply)
    session.save()  # update updated_at

    if session.title == 'New Chat':
        session.title = user_message[:60]
        session.save()

    return JsonResponse({
        'reply': reply,
        'session_id': session.session_id,
    })


@login_required_custom
def chatbot_new(request):
    user = request.current_user
    session = ChatSession.objects.create(user=user, title='New Chat')
    return redirect(f'/chatbot/?session_id={session.session_id}')


@login_required_custom
def chatbot_delete(request, session_id):
    user = request.current_user
    session = get_object_or_404(ChatSession, pk=session_id, user=user)
    session.delete()
    return redirect('chatbot')
