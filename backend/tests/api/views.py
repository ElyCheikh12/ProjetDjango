from django.http import HttpResponse
from django.shortcuts import redirect
from rest_framework.response import Response
from rest_framework import generics
from rest_framework.decorators import api_view 
# from rest_framework.exceptions import AuthenticationFailed 
from rest_framework.views import APIView
# from django.contrib.auth import authenticate
from rest_framework import status
from ..models import Emprunts, Livre, User
from .serializers import AddUserSerializer, CreateNewLivreSerializer, EmprunteLivreSerializer, HistoryLivreEmprunterSeializer, ListLivreSerializer, LoginSerializer, RetourLivreSerialiser, UtilisateurSerializer, listLivreEmprunterSeializer 


from rest_framework_simplejwt.tokens import RefreshToken
# from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import IsAuthenticated
# from rest_framework_simplejwt.tokens import RefreshToken
# from rest_framework.response import Response
# from rest_framework.views import APIView


from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
# from .serializers import CustomTokenObtainPairSerializer



class LoginView(APIView):
    # serializer_class = LoginSerializer

    def post(self, request):
        # Initialiser le serializer avec les données de la requête
        serializer = LoginSerializer(data=request.data)

        # Vérifier si les données du serializer sont valides
        if serializer.is_valid():
            user = serializer.validated_data['user']  # Récupérer l'utilisateur validé
            
            # Générer les tokens de rafraîchissement et d'accès pour l'utilisateur
            token = RefreshToken.for_user(user)

            # Sérialiser les données de l'utilisateur (facultatif si vous voulez inclure des infos utilisateur)
            data = {
                "email": user.email,
                "id": user.id,
                "token": {
                    "refresh": str(token),
                    "access": str(token.access_token)
                }
            }
            return Response(data)

        # Si la validation échoue, retourner les erreurs
        return Response(serializer.errors, status=400)



class CreateNewLivre(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
            
            serializer=CreateNewLivreSerializer(data=request.data)

            if serializer.is_valid():
                  serializer.save()
                  return Response(serializer.data)
            
            return Response(serializer.errors)


        



class AddUserView(APIView):
      
      def post(self, request, *args , **kwargs):
            
            serializer=AddUserSerializer(data=request.data)

            if serializer.is_valid():
                  serializer.save()
                  return Response(serializer.data)
            
            return  Response(serializer.errors)
                  


class ListLivreView(APIView):
     #  permission_classes=[IsAuthenticated]
      
      def get(self, request):
        listLivre=Livre.objects.all()
        serializer=ListLivreSerializer(listLivre, many=True)

        return Response(serializer.data)


        
              



class EmprunteLivreView(APIView):
     
      def post(self, request):
          serializer=EmprunteLivreSerializer(data = request.data)
          if serializer.is_valid():
               
               # chercher si le client a deja emprnter le livre si le cas elle ne permet pas de emprunter autre livre de ce type si il retour l'ancien livre
               livreEmprunterDeja=Emprunts.objects.filter(id_User=request.data['id_User'] ,id_livreEmprunter=request.data['id_livreEmprunter'],date_Retour=None).all()
               if not livreEmprunterDeja.exists():
                     livre=serializer.validated_data['id_livreEmprunter']
                     if livre.nombre_dexemplaires_disponibles > 0 :
                         
                         a=serializer.save()
                         # verifie_emprunt = VerifieEmpruntes.objects.create(livreEmprunte=a)
                         
                         

                         livre.nombre_dexemplaires_disponibles-=1
                         livre.save()
                         # return Response(.data)
                         
                      
                     else :
                        return Response({
                         'details':"Aucun Livre disponible"
                    })
                 
             
              
                   
               else :
                    return Response({
                       'details':f"Tu peut pas Emprunter ce livre car vous avez deja une version pas encore retourner {request.data['id_User']}    {request.data['id_livreEmprunter']}   {livreEmprunterDeja}"
                   })
                
          return Response(serializer.errors)
     
     


@api_view(['GET'])
def historyBooks(request,pk):
     
    try:
     bookEmprunt=Emprunts.objects.filter(id_User=pk).all()
    except Emprunts.DoesNotExist:
     return Response( {
          "Msg":"NO Book Found ..... "
     })
        
    serializer=HistoryLivreEmprunterSeializer(bookEmprunt, many=True)
    
        
    return Response(serializer.data)
    #  return Response(serializer.errors)

     
     
          
               




class listLivreEmprunter(APIView):
     
     def get(self , request):
          allLivreEmprutnter=Emprunts.objects.all()
          serializer=listLivreEmprunterSeializer(allLivreEmprutnter, many=True)
          return Response(serializer.data)
          
           


@api_view(['PUT'])     
def retourLivreView(request, pk):
     if request.method== 'PUT':
          bookEmprunted=Emprunts.objects.get(id=pk)
          bookEmprunted.retourl_livre()
          serializer = RetourLivreSerialiser(bookEmprunted, data=request.data )
          if serializer.is_valid():
               serializer.save()
               return Response(serializer.data)
          return Response(serializer.errors)



         
           


@api_view(['GET'])
def viewDetailsBook(request, pk):
     if request.method=='GET':
          bookDetail=Livre.objects.get(id=pk)
          serializer=ListLivreSerializer(bookDetail)
          
          return Response(serializer.data)
          
          

@api_view(['GET'])
def listUserView(request) :
     if request.method == 'GET':
          dataUser=User.objects.all()
          userSerializer=UtilisateurSerializer(dataUser , many=True)
          return Response(userSerializer.data)


          
          
     

# class LoginUser(APIView):
#       def post(self , request, *args , **kwargs):
            
#       #     user=Utilisateur.get_object_or_404(Utilisateur,email=request.data['email'], password=request.data['password'])

#           serializer=LoginUserSerializer(data=request.data)

#           if serializer.is_valid():
#             #  user = serializer.validated_data['user']
#             #  user=Utilisateur.objects.get(email=request.data['email'], , password=request.data['password'])
#             #  return Response({'msg': "Data for User is Autnetificatd ","a": serializer.data})

#              return Response({"message": "Connexion réussie", "email":user.email , "mdp":user.password})


#       #     return Response(serializer.data)
       
#           return Response(serializer.errors)



























































































# from rest_framework import viewsets
# from ..models import Test,Autheur
# from .serializers import AfficheAllArticlebyAutheurSerializer, TestSeriliazer,AutheurSerializer,countAuthuerSerilaizer

# from .serializers import CountAuthuerSerializer,CountAutheurSerializer
# from rest_framework.response import Response
# class CreateAutheurView(generics.CreateAPIView):
#     model=Autheur
#     serializer_class=AutheurSerializer


# class UpdateAutheurView(generics.UpdateAPIView):
#     model=Autheur
#     serializer_class=AutheurSerializer
#     lookup_url_kwarg='id_Update_Authuer'
#     def get_queryset(self):
#         return super(Autheur.objects.all())

# class AutheurViewSet(generics.ListAPIView):
#     queryset=Autheur.objects.all()
#     serializer_class=AutheurSerializer

# class AutheurDetailsViewSet(generics.RetrieveAPIView):
#     queryset=Autheur.objects.all()
#     serializer_class=AutheurSerializer
#     lookup_url_kwarg='id_Autheur'


# class TextViewSet(generics.ListAPIView):
#     queryset=Test.objects.all()
#     serializer_class=TestSeriliazer




# class AfficheAllArticlebyAutheurViewSet(generics.ListAPIView):
#     queryset=Test.objects.all()
#     serializer_class=AfficheAllArticlebyAutheurSerializer




# class CountAutheurView(generics.ListAPIView):
#     # Model=Autheur
#     queryset=Autheur.objects.all()
#     serializer_class=CountAuthuerSerializer

# class CoauntAutheurView(generics.ListAPIView):
#     # Model=Autheur
#     queryset=Autheur.objects.all()
#     serializer_class=CountAutheurSerializer


# class CountAutheurView(APIView):
#     def get(self, request, *args, **kwargs):
#         # Calculer le nombre total d'auteurs dans la base de données
#         total_users= Autheur.objects.count()
#         serializer_class=CountAutheurSerializer(total_users,many=False)
#         # Passer cette valeur au serializer
#         # serializer = CountAutheurSerializer(total_users, many=False)
        
#         # Retourner la réponse
#         return Response(serializer_class.data)

# class TotatAutheurView(generics.ListAPIView):
#     def  get(self, request, *args, **kwargs):
            
#             total_users=Autheur.objects.count()
#             return Response({'total_users':total_users})

# class TestViewSet(ModelViewSet):
#     queryset=Test.objects.all()
#     # queryset = Test.objects.select_related('autheur').all() 
#     serializer_class=TestSeriliazer


# class AddArticleViewSet():
#     queryset=Test.


# class AutheurViewSet(ModelViewSet):
#     queryset=Autheur.objects.all()
#     serializer_class=AutheurSerializer


# class AfficheAllArticlebyAutheurViewSet(ModelViewSet):
   
#     serializer_class=AfficheAllArticlebyAutheurSerializer
           
#     def get_queryset(self):
        
#         autheur_id=self.kwargs.get('autheur_id')
#         return Test.objects.filter(autheur__id=autheur_id)