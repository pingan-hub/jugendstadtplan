from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect

from .forms import ChangeProposalForm
from map.models import Location


def index(request: HttpRequest) -> HttpResponse:
    """
    This function handles the propose_change view. It returns the form to
    propose a change on GET or when validation fails. Valid proposals
    are saved before redirecting to the map.

    :param request: The request this view gets called with.
    :type request: HttpRequest
    :return: An HTTP response with the form to propose a change or to redirect
             to the 'map' view.
    :rtype: HttpResponse
    """
    location_id = request.GET.get('id')
    if request.method == 'POST':
        form = ChangeProposalForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('/map')
        # Allow a new selection if the original location no longer exists.
        location = form.cleaned_data.get('location_to_change')
        location_id = location.pk if location_id and location else None
    else:
        form = ChangeProposalForm(initial={'location_to_change': location_id})
        location = Location.objects.get(pk=location_id) if location_id else None

    location_title = location.title if location else ''

    context = {'location_id': location_id, 'location_title': location_title, 'form': form}
    return render(request, 'propose_change/index.html', context)
