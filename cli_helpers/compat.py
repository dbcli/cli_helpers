# -*- coding: utf-8 -*-
"""Operating system compatibility support."""

import csv as csv
import sys
from collections import UserDict as UserDict
from decimal import Decimal
from io import StringIO as StringIO
from itertools import zip_longest as zip_longest
from types import SimpleNamespace
from typing import TYPE_CHECKING

WIN = sys.platform.startswith("win")
MAC = sys.platform == "darwin"

text_type = str
binary_type = bytes
coercible_to_binary_types = (bytes, bytearray, memoryview)
int_types = (int,)


HAS_PYGMENTS = True
try:
    from pygments.formatters.terminal256 import (
        Terminal256Formatter as Terminal256Formatter,
    )
    from pygments.formatters.terminal256 import (
        TerminalTrueColorFormatter as TerminalTrueColorFormatter,
    )
    from pygments.token import Token as Token
except ImportError:
    HAS_PYGMENTS = False
    if not TYPE_CHECKING:
        Terminal256Formatter = None
        TerminalTrueColorFormatter = None
        Token = SimpleNamespace()
        Token.Output = SimpleNamespace()
        Token.Output.Header = None
        Token.Output.OddRow = None
        Token.Output.EvenRow = None
        Token.Output.Null = None
        Token.Output.TableSeparator = None
        Token.Results = SimpleNamespace()
        Token.Results.Header = None
        Token.Results.OddRow = None
        Token.Results.EvenRow = None


float_types = (float, Decimal)
