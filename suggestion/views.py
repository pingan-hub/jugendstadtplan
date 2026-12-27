from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect

from .forms import LocationForm


def index(request: HttpRequest) -> HttpResponse:
    """
    This returns a page with the form to suggest a new location, if the given
    request is a 'GET' or a suggestion needs corrections. Valid suggestions
    are saved before redirecting to the map.

    :param request: The HTTP request by which the view is requested.
    :type request: HttpRequest
    :return: The HTTP response with the suggestion page or the response
             redirecting to the 'map' view.
    :rtype: HttpResponse
    """
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    if request.method == 'POST':
        form = LocationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('/map')
        # Show the coordinate fields if a hidden map value needs correction.
        if 'latitude' in form.errors or 'longitude' in form.errors:
            lat = lng = None
    else:
        form = LocationForm(initial={'latitude': lat, 'longitude': lng})
    context = {'lat': lat,
               'lng': lng,
               'form': form}
    return render(request,
                  'suggestion/index.html',
                  context)
