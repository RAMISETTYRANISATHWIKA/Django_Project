# DJANGO IMPORTS

from unittest import result

from django.shortcuts import (
    render,
    redirect,
)

from django.contrib.auth import (
    authenticate,
    login,
    logout,
)

from django.contrib.auth.decorators import (
    login_required,
)


# DJANGO REST FRAMEWORK IMPORTS

from rest_framework import (
    viewsets,
    status,
)

from rest_framework.decorators import (
    api_view,
)

from rest_framework.response import (
    Response,
)


# MODEL IMPORTS

from .models import (
    Fresher,
    DailyProgress,
    Assignment,
    Project,
)


# FORM IMPORTS

from .forms import (
    FresherForm,
    ProgressForm,
    AssignmentForm,
    ProjectForm,
)


# SERIALIZER IMPORTS

from .serializers import (
    FresherSerializer,
    ProgressSerializer,
    AssignmentSerializer,
    ProjectSerializer,
)


# MONGODB IMPORT

from .mongodb import (
    freshers_collection
)


# ==================================
# LOGIN
# ==================================

def login_page(request):

    message = ""

    if request.method == "POST":

        username = request.POST.get(
            "username"
        )

        password = request.POST.get(
            "password"
        )

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is not None:

            login(
                request,
                user,
            )

            return redirect(
                "dashboard"
            )

        message = (
            "Invalid username or password"
        )

    return render(
        request,
        "login.html",
        {
            "message": message
        },
    )


# ==================================
# LOGOUT
# ==================================

def logout_page(request):

    logout(request)

    return redirect(
        "login"
    )


# ==================================
# DASHBOARD
# ==================================

@login_required
def dashboard(request):

    data = {

        "freshers":
            Fresher.objects.count(),

        "progress":
            DailyProgress.objects.count(),

        "assignments":
            Assignment.objects.count(),

        "projects":
            Project.objects.count(),

    }

    return render(
        request,
        "dashboard.html",
        data,
    )




# ==================================
# FRESHER REGISTRATION
# ==================================

@login_required
def register(request):

    form = FresherForm(request.POST or None)

    if form.is_valid():

        fresher = form.save()

        freshers_collection.insert_one({
            "employee_id": fresher.employee_id,
            "name": fresher.name,
            "email": fresher.email,
            "phone": fresher.phone,
            "technology": fresher.technology,
            "batch": fresher.batch,
            "joining_date": str(fresher.joining_date),
        })

        return redirect("dashboard")

    print(form.errors)   # <-- Add this line , To review errors

    return render(
        request,
        "register.html",
        {"form": form},
    )
# ==================================
# DAILY PROGRESS
# ==================================

@login_required
def progress(request):

    form = ProgressForm(
        request.POST or None
    )

    if form.is_valid():

        progress=form.save()

        return redirect(
            "dashboard"
        )

    return render(
        request,
        "progress.html",
        {
            "form": form
        },
    )


# ==================================
# ASSIGNMENT
# ==================================

@login_required
def assignment(request):

    form = AssignmentForm(
        request.POST or None
    )

    if form.is_valid():

        form.save()

        return redirect(
            "dashboard"
        )

    return render(
        request,
        "assignment.html",
        {
            "form": form
        },
    )


# ==================================
# PROJECT TRACKER
# ==================================

@login_required
def project(request):

    form = ProjectForm(
        request.POST or None
    )

    if form.is_valid():

        form.save()

        return redirect(
            "dashboard"
        )

    return render(
        request,
        "project.html",
        {
            "form": form
        },
    )


# ==================================
# DJANGO REST APIs
# ==================================

class FresherAPI(
    viewsets.ModelViewSet
):

    queryset = (
        Fresher.objects.all()
    )

    serializer_class = (
        FresherSerializer
    )


class ProgressAPI(
    viewsets.ModelViewSet
):

    queryset = (
        DailyProgress.objects.all()
    )

    serializer_class = (
        ProgressSerializer
    )


class AssignmentAPI(
    viewsets.ModelViewSet
):

    queryset = (
        Assignment.objects.all()
    )

    serializer_class = (
        AssignmentSerializer
    )


class ProjectAPI(
    viewsets.ModelViewSet
):

    queryset = (
        Project.objects.all()
    )

    serializer_class = (
        ProjectSerializer
    )


# ==================================
# MONGODB FRESHER API
# ==================================

# ==================================
# MONGODB FRESHER API
# ==================================

@api_view(
    ["GET", "POST", "PUT", "PATCH", "DELETE"]
)
def mongo_fresher_api(request):

    if request.method == "POST":

        try:

            # Get data from Postman
            employee_id = request.data.get("employee_id")
            name = request.data.get("name")
            email = request.data.get("email")
            phone = request.data.get("phone")
            technology = request.data.get("technology")
            batch = request.data.get("batch")
            joining_date = request.data.get("joining_date")

            # Save into SQLite
            fresher = Fresher.objects.create(
                employee_id=employee_id,
                name=name,
                email=email,
                phone=phone,
                technology=technology,
                batch=batch,
                joining_date=joining_date,
            )

            # Save into MongoDB
            mongo_data = {
                "employee_id": employee_id,
                "name": name,
                "email": email,
                "phone": phone,
                "technology": technology,
                "batch": batch,
                "joining_date": joining_date,
            }

            mongo_result = freshers_collection.insert_one(mongo_data)

            response_data = mongo_data.copy()

            response_data["_id"] = str(mongo_result.inserted_id)

            return Response(
                {
                    "message": "Fresher inserted successfully",
                    "sqlite_id": fresher.id,
                    "mongodb_id": str(mongo_result.inserted_id),
                    "data": response_data,
                },
                status=status.HTTP_201_CREATED,
            )

        except Exception as e:

            return Response(
                {
                 "error": str(e)
                },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    elif request.method == "GET":

        freshers = []


        for fresher in freshers_collection.find():

            fresher["_id"] = str(
                fresher["_id"]
            )

            freshers.append(
                fresher
            )


        return Response(

            freshers,

            status=status.HTTP_200_OK

        )


    elif request.method == "PUT":

        employee_id = request.data.get(
            "employee_id"
        )


        updated_data = request.data


        result = freshers_collection.update_one(

            {
                "employee_id":
                    employee_id
            },

            {
                "$set":
                    updated_data
            }

        )
        


        return Response(

            {
                "message":
                    "Fresher updated successfully"
            },

            status=status.HTTP_200_OK

        )


    elif request.method == "PATCH":

        employee_id = request.data.get(
            "employee_id"
        )


        update_data = request.data.copy()


        update_data.pop(
            "employee_id",
            None
        )


        result = freshers_collection.update_one(

            {
                "employee_id":
                    employee_id
            },

            {
                "$set":
                    update_data
            }

        )


        return Response(

            {
                "message":
                    "Fresher partially updated successfully"
            },

            status=status.HTTP_200_OK

        )


    elif request.method == "DELETE":

        employee_id = request.data.get("employee_id")

        # Delete from SQLite
        sqlite_deleted, _ = Fresher.objects.filter(
            employee_id=employee_id
        ).delete()

        # Delete from MongoDB
        mongo_result = freshers_collection.delete_one(
            {
                "employee_id": employee_id
            }
        )

        if sqlite_deleted == 0 and mongo_result.deleted_count == 0:

            return Response(
                {
                    "message": "Employee ID not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {
                "message": "Fresher deleted successfully"
            },
            status=status.HTTP_200_OK
        )