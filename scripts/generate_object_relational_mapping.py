"""
Generates the object-relational mapping classes of the package from its dataclasses.

ORMatic maps a dataclass to a table by itself; a class it cannot map is mapped by hand,
as an :class:`AlternativeMapping`.
"""

from __future__ import annotations

from dataclasses import dataclass, field, is_dataclass
from enum import Enum
from pathlib import Path

from krrood.class_diagrams.class_diagram import ClassDiagram
from krrood.class_diagrams.utils import classes_of_package
from krrood.ormatic.data_access_objects.alternative_mappings import AlternativeMapping
from krrood.ormatic.helper import OrmaticInterfaceInformation
from krrood.ormatic.ormatic import ORMatic
from krrood.utils import recursive_subclasses

import judo_rules_as_code
import judo_rules_as_code.object_relational_mapping

# %% generation


@dataclass(kw_only=True)
class ObjectRelationalMappingGeneration:
    """
    Writes the package's object-relational mapping interface from its dataclasses.
    """

    interface_path: Path = field(
        default_factory=lambda: (
            Path(judo_rules_as_code.object_relational_mapping.__file__).parent
            / "ormatic_interface.py"
        )
    )
    """
    The file ORMatic writes, which git ignores.
    """

    def mapped_classes(self) -> set[type]:
        """
        The package's dataclasses mapped to tables: all but the mapping's own classes,
        the hand-written mappings, the exceptions, and the enums with the dataclasses
        their members are instances of, since a column holds an enum; the table of an
        enum's member could never be read back from.
        """
        candidates = set(classes_of_package(judo_rules_as_code)) - set(
            classes_of_package(judo_rules_as_code.object_relational_mapping)
        )
        enum_member_types = {
            base
            for candidate in candidates
            if issubclass(candidate, Enum)
            for base in candidate.__mro__
        }
        return {
            mapped
            for mapped in candidates
            if is_dataclass(mapped)
            and mapped not in enum_member_types
            and not issubclass(mapped, Exception)
            and not issubclass(mapped, AlternativeMapping)
        }

    def alternative_mappings(
        self, *, mapped: set[type]
    ) -> list[type[AlternativeMapping]]:
        """
        :param mapped: The classes the interface maps.
        :return: The hand-written mappings standing in for one of them.
        """
        return [
            mapping
            for mapping in recursive_subclasses(AlternativeMapping)
            if mapping.original_class() in mapped
        ]

    def write_interface(self) -> None:
        """
        Write :attr:`interface_path`, replacing what stands there.
        """
        mapped = self.mapped_classes()
        ormatic = ORMatic(
            class_dependency_graph=ClassDiagram(
                classes=sorted(mapped, key=lambda mapped_class: mapped_class.__name__)
            ),
            interface_information=OrmaticInterfaceInformation(
                alternative_mappings=self.alternative_mappings(mapped=mapped)
            ),
        )
        ormatic.make_all_tables()
        with self.interface_path.open("w") as interface_file:
            ormatic.to_sqlalchemy_file(file=interface_file)


if __name__ == "__main__":
    ObjectRelationalMappingGeneration().write_interface()
