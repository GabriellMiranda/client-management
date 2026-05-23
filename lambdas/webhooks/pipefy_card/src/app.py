"""Lambda para webhooks do Pipefy — POST /webhooks/pipefy/card-updated."""

from common.resource import BaseResource
from post import PostHandler


class PipefyCardResource(BaseResource):
  """Resource para POST /webhooks/pipefy/card-updated."""

  def post(self):
    return PostHandler(self).execute()


def handler(event, context):
  return PipefyCardResource(event, context).serve()
