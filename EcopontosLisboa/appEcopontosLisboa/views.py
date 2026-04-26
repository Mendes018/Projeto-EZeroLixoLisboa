from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from .models import CollectionPoint
from .forms import UserLoginForm, UserRegistrationForm
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.http import HttpResponse
from django.contrib.auth import get_user_model

def home(request):
    # Lê o parâmetro "search" do URL (ex: /?search=Lisboa)
    # Se não existir, fica como string vazia
    search = request.GET.get('search', '')

    # Começa com todos os pontos válidos (com coordenadas)
    collection_points = CollectionPoint.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False,
        #postal_code__regex=r'^[12]'
    )

    # Se o utilizador escreveu alguma coisa, filtra por localidade ou morada
    # __icontains = "contém este texto", sem distinguir maiúsculas/minúsculas
    if search:
        collection_points = collection_points.filter(
            locality__icontains=search
        ) | collection_points.filter(
            address__icontains=search
        )

    return render(request, 'appEcopontosLisboa/home.html', {
        'collection_points': collection_points,
        'search': search,  # enviamos o valor de volta para manter o texto no campo
    })

def collection_point_detail(request, pk):
    # pk = primary key = o id do ponto que o utilizador quer ver
    # get_object_or_404 tenta buscar o ponto com esse id
    # se não existir, mostra automaticamente uma página de erro 404
    point = get_object_or_404(CollectionPoint, pk=pk)
    return render(request, 'appEcopontosLisboa/detail.html', {
        'point': point
    })

def reee_info(request):
    return render(request, 'appEcopontosLisboa/reee.html')

def about(request):
    return render(request, 'appEcopontosLisboa/about.html')

def data_stats(request):
    return render(request, 'appEcopontosLisboa/data.html')

def types(request):
    return render(request, 'appEcopontosLisboa/types.html')

def process_login(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return JsonResponse({'success': True})
            else:
                return JsonResponse({'success': False, 'errors': 'Credenciais inválidas. Tente novamente.'})
        return JsonResponse({'success': False, 'errors': 'Preencha todos os campos corretamente.'})
    return JsonResponse({'success': False, 'errors': 'Método não permitido.'})

def process_register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data.get('password'))
            user.is_active = False 
            user.save()
            # 2. Gerar o link seguro
            # Transformar o ID do utilizador num código seguro
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            # Gerar um token único para este utilizador
            token = default_token_generator.make_token(user)
            # Descobrir o domínio do servidor (ex: localhost:8000)
            dominio = request.get_host()
            link_ativacao = f"http://{dominio}/ativar/{uid}/{token}/"
            # 3. Enviar o e-mail
            assunto = 'Ativação de Conta - E-Lixo Zero Lisboa'
            mensagem = f"""Olá {user.username},
            
                    Obrigado por te registares! Para ativar a tua conta, clica no link abaixo:
                    {link_ativacao}
                    Obrigado,
                    Equipa E-Lixo Zero Lisboa"""
            
            send_mail(
                assunto,
                mensagem,
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=False,
            )

            return JsonResponse({'success': True})
        else:
            # Recolher erros do formulário
            errors = dict(form.errors.items())
            return JsonResponse({'success': False, 'errors': errors})
    return JsonResponse({'success': False, 'errors': 'Método não permitido.'})

def activate(request, uidb64, token):
    User = get_user_model()
    try:
        # Descodificar o UID para descobrir qual é o utilizador
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    # Se o utilizador existir e o token do link for válido
    if user is not None and default_token_generator.check_token(user, token):
        # 1. Ativa a conta e guarda na Base de Dados
        user.is_active = True
        user.save()
        # 2. Faz o login automático do utilizador
        # Precisamos de indicar qual o "backend" de autenticação porque não usámos a função authenticate()
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        # 3. Reencaminha para a página principal do site
        return redirect('home')
    else:
        return HttpResponse("<h2>Erro!</h2><p>O link de ativação é inválido ou já expirou.</p>")

def logout_user(request):
    logout(request)
    return redirect('home')

def process_contact(request):
    if request.method == 'POST':
        # Verifica se está logado
        if not request.user.is_authenticated:
            return JsonResponse({'success': False, 'errors': 'Tens de ter sessão iniciada para enviar mensagens.'})
            
        email = request.POST.get('email')
        mensagem = request.POST.get('mensagem')
        
        if not email or not mensagem:
            return JsonResponse({'success': False, 'errors': 'Por favor, preenche todos os campos.'})
            
        assunto = f'Nova Mensagem de Contacto - {request.user.username}'
        corpo = f"Mensagem de: {request.user.username} ({email})\n\n{mensagem}"
        
        try:
            # Enviar para o email configurado como HOST_USER
            send_mail(
                assunto,
                corpo,
                settings.EMAIL_HOST_USER, 
                [settings.EMAIL_HOST_USER], 
                fail_silently=False,
            )
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'errors': 'Erro ao enviar e-mail. Tenta novamente mais tarde.'})
            
    return JsonResponse({'success': False, 'errors': 'Método inválido.'})
