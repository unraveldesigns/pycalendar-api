from pycalendar_api.models import ApiHealth

from .base import ApiCall, AsyncResourceMixin, BaseMixin, SyncResourceMixin
from .urls import ENDPOINTS


class HealthsCalls(BaseMixin):
    """Builds the `ApiCall` of the Health domain. Shared by the sync and async resources."""

    resource_name = "health"
    endpoints = ENDPOINTS

    def _api_call(self) -> ApiCall:
        # `join` keeps an absolute URL as is, and resolves a path from the host root: the health check is outside of `/api/v1`
        url = self.client.base_url.join(self.endpoint_by_operation('api'))
        return ApiCall(str(url), model_type=ApiHealth)


class HealthsResource(SyncResourceMixin, HealthsCalls):
    """Health of the API, available as `api.health()`"""

    def api(self) -> ApiHealth:
        """Check the health of the API. Serves as a heartbeat for integrations.

        Returns:
            ApiHealth: Health Status of the API
        """
        return self._fetch(self._api_call())


class AsyncHealthsResource(AsyncResourceMixin, HealthsCalls):
    """Async version of `HealthsResource`"""

    async def api(self) -> ApiHealth:
        """Check the health of the API. See `HealthsResource.api`"""
        return await self._fetch(self._api_call())
