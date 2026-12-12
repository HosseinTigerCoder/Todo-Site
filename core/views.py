from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from datetime import datetime,time,timedelta
from .models import Task,Category
from .forms import EditTaskForm,TaskForm,CategoryForm

# Create your views here.
class HomeView(View):
    def get(self,request):
        return render(request,'home.html',{})

class TaskListView(LoginRequiredMixin,View):
    login_url = 'login'
    
    def get(self,request):
        categories = Category.objects.filter(user=request.user)
        category_id = request.GET.get('category',"all")
        today = timezone.localdate()
        period = request.GET.get('period','today')
        queryset = Task.objects.filter(user=request.user)
        if category_id != 'all':
            try:
                category_id = int(category_id)
            except(ValueError,TypeError):
                category_id = 'all'

        if category_id != 'all':
            queryset = queryset.filter(category_id=category_id,category__user=request.user)

        tz = timezone.get_current_timezone()
        start_today = timezone.make_aware(datetime.combine(today,time.min),tz)
        start_tomorrow = timezone.make_aware(datetime.combine(today + timedelta(days=1),time.min),tz)

        if period == 'today':
            queryset = queryset.filter(reminder_date__gte=start_today,reminder_date__lt=start_tomorrow)
        elif period == 'tomorrow':
            end = timezone.make_aware(datetime.combine(today + timedelta(days=2),time.min),tz)
            queryset = queryset.filter(reminder_date__gte=start_tomorrow,reminder_date__lt=end)
        elif period == 'week':
            end = timezone.make_aware(datetime.combine(today + timedelta(days=8),time.min),tz)
            queryset = queryset.filter(reminder_date__gte=start_today,reminder_date__lt=end)
        elif period == 'expired':
            queryset = queryset.filter(reminder_date__lt=start_today,status=False)
        elif period == 'no_date':
            queryset = queryset.filter(reminder_date__isnull=True)
        elif period == 'all':
            pass
        else:
            period = 'today'
            queryset = queryset.filter(reminder_date__gte=start_today,reminder_date__lt=start_tomorrow)
            
        form = TaskForm(user=request.user)
        context = {'tasks':queryset,'form':form,'today':start_today,'selected_period':period,'categories':categories,'active_category':str(category_id)}
        return render(request,'tasks.html',context)
    
    def post(self,request):
        form = TaskForm(request.POST,user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()

            messages.success(request,'وظیفه جدید ایجاد شد.')
            return redirect('tasks')

        categories = Category.objects.filter(user=request.user)
        queryset = Task.objects.filter(user=request.user)

        context = {'tasks':queryset,'form':form,'categories': categories,'selected_period':'today','active_category':'all',
                   'today': timezone.localtime().replace(
                    hour=0, minute=0, second=0, microsecond=0
                )}
        return render(request,'tasks.html',context)

class CheckTaskView(LoginRequiredMixin,View):
    login_url = 'login'

    def post(self,request,pk):
        task = get_object_or_404(Task,pk=pk,user=request.user)

        task.status = not task.status

        if task.status:
            task.completed_at = timezone.now()
        else:
            task.completed_at = None

        task.save(update_fields=['status','completed_at'])

        return redirect('tasks')
    
class EditTaskView(LoginRequiredMixin,View):
    login_url = 'login'

    def get(self,request,pk):
        task = get_object_or_404(Task,pk=pk,user=request.user)
        form = EditTaskForm(instance=task,user=request.user)
        return render(request,'edit-task.html',{'form':form})
    
    def post(self,request,pk):
        task = get_object_or_404(Task,pk=pk,user=request.user)
        form = EditTaskForm(request.POST,instance=task,user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request,'کار ویرایش شد.')
            return redirect('tasks')
        return render(request, 'edit-task.html', {'form': form})

class DeleteTaskView(LoginRequiredMixin,View):
    login_url = 'login'

    def post(self,request,pk):
        task = get_object_or_404(Task,pk=pk,user=request.user)
        task.delete()
        messages.success(request,'وظیفه با موفقیت حذف شد.')
        return redirect('tasks')
    
def about(request):
    return render(request,'contact-us.html')

class CategoryListView(LoginRequiredMixin,View):

    login_url = 'login'

    def get(self,request):
        form = CategoryForm()

        categories = Category.objects.filter(user=request.user)

        return render(request,'categories.html',{'form':form,'categories':categories})

    def post(self,request):
        form = CategoryForm(request.POST)

        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request,'دسته بندی جدید ایجاد شد.')

            return redirect('categories')
        
        categories = Category.objects.filter(user=request.user)
        return render(request,'categories.html',{'form':form,'categories':categories})

class CategoryUpdateView(LoginRequiredMixin,View):
    login_url = 'login'

    def get(self,request,pk):
        category = get_object_or_404(Category,pk=pk,user=request.user)
        form = CategoryForm(instance=category)
        return render(request,'category_edit.html',{'category':category,'form':form})

    def post(self,request,pk):
        category = get_object_or_404(Category,pk=pk,user=request.user)
        form = CategoryForm(request.POST,instance=category)

        if form.is_valid():
            form.save()
            messages.success(request,'دسته بندی با موفقیت ویرایش شد.')
            return redirect('categories')
        return render(request,'category_edit.html',{'category':category,'form':form})

class CategoryDeleteView(LoginRequiredMixin,View):
    login_url = 'login'
    def get(self,request,pk):
        category = get_object_or_404(Category,pk=pk,user=request.user)
        return render(request,'category_delete.html',{'category':category})

    def post(self,request,pk):
        category = get_object_or_404(Category,pk=pk,user=request.user)
        category.delete()
        messages.success(request,'دسته بندی با موفقیت حذف شد.')
        return redirect('categories')