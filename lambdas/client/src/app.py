"""Lambda para criação de clientes — POST /clientes."""

from common.resource import BaseResource
from post import PostHandler


class ClientResource(BaseResource):
  """Resource para POST /clientes."""

  def post(self):
    return PostHandler(self).execute()


def handler(event, context):
  return ClientResource(event, context).serve()
