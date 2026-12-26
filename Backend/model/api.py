from typing import get_args

from fastapi import APIRouter, HTTPException, status
from model.base import Aliquot, Batch, Experiment
from model.sequencing import SamplePreparation, SequencingStrategy
from model.user import User


class ModelApi(APIRouter):
    def __init__(self):
        super().__init__()

        self.add_api_route("/{model_name}", self.get_model_description, methods=["GET"])

    def get_model_description(self, model_name: str):
        model = {
            'Aliquot': Aliquot,
            'Batch' : Batch,
            'Experiment': Experiment,
            'SamplePreparation': SamplePreparation,
            'SequencingStrategy': SequencingStrategy,
            'User': User,
        }.get(model_name, None)
        if model is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"Model {model_name} not found")
        fields = []

        for name, field in model.model_fields.items():
            annotation = field.annotation
            args = get_args(annotation)
            optional = type(None) in args

            # Unwrap Optional[T] / T | None
            if optional:
                annotation = next(arg for arg in args if arg is not type(None))

            type_name = getattr(annotation, "__name__", str(annotation))

            item = {"name": name, "type": type_name}
            if optional:
                item["optional"] = True
            if hasattr(field,'frozen') and field.frozen:
                item["form"] = "fixed"
            if hasattr(field,'repr') and not field.repr:
                item["form"] = "hidden"
            extra = getattr(field, "json_schema_extra", None)
            if extra is not None and 'unit' in extra:
                item["unit"] = extra.get('unit')
            fields.append(item)

        return fields
