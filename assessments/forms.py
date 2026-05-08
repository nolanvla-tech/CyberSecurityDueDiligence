from django import forms

from .models import Company


class BootstrapFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.RadioSelect):
                continue
            css = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{css} form-control".strip()


class CompanyForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Company
        fields = [
            "name",
            "industry",
            "employee_count",
            "annual_revenue",
            "hq_location",
            "website",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
            "industry": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
        self.fields["annual_revenue"].help_text = "Enter annual revenue in USD."


class StartAssessmentForm(forms.Form):
    company = forms.ModelChoiceField(queryset=Company.objects.none())

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["company"].queryset = Company.objects.filter(created_by=user)
        self.fields["company"].widget.attrs.update({"class": "form-select"})
