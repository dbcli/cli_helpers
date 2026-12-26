Quickstart
==========

Displaying Tabular Data
-----------------------


The Basics
++++++++++

CLI Helpers provides a simple way to display your tabular data (columns/rows) in a visually-appealing manner::

    >>> from cli_helpers import tabular_output

    >>> data = [[1, 'Asgard', True], [2, 'Camelot', False], [3, 'El Dorado', True]]
    >>> headers = ['id', 'city', 'visited']

    >>> lines = tabular_output.format_output(iter(data), headers, format_name='simple')
    >>> for line in lines:
    ...     print(line)
    id  city       visited
    --  ---------  -------
     1  Asgard     True
     2  Camelot    False
     3  El Dorado  True

Let's take a look at what we did there.

1. We imported the :mod:`~cli_helpers.tabular_output` module. This module gives us access to the :func:`~cli_helpers.tabular_output.format_output` function.

2. Next we generate some data. Plus, we need a list of headers to give our data some context.

3. We format the data using the ``simple`` format. Built-in formats return an
   iterator of strings. The loop prints each line as it reads it. To keep the
   lines for later, use ``list(lines)`` before consuming the iterator.


Display Formats
+++++++++++++++

The best way to see the various display formats is to use the
:class:`~cli_helpers.tabular_output.TabularOutputFormatter` class. This is
what the :func:`~cli_helpers.tabular_output.format_output` function in our
first example uses behind the scenes.

Use ``supported_formats`` to see which formats are available. For example,
let's check that the formatter supports ``fancy_grid``::

    >>> from cli_helpers.tabular_output import TabularOutputFormatter
    >>> formatter = TabularOutputFormatter()
    >>> 'fancy_grid' in formatter.supported_formats
    True

This time, join the lines with newline characters to print the whole table
at once::

    >>> data = [[1, 'Asgard', True], [2, 'Camelot', False], [3, 'El Dorado', True]]
    >>> headers = ['id', 'city', 'visited']
    >>> print("\n".join(formatter.format_output(iter(data), headers, format_name='fancy_grid')))
    ╒════╤═══════════╤═════════╕
    │ id │ city      │ visited │
    ╞════╪═══════════╪═════════╡
    │  1 │ Asgard    │ True    │
    ├────┼───────────┼─────────┤
    │  2 │ Camelot   │ False   │
    ├────┼───────────┼─────────┤
    │  3 │ El Dorado │ True    │
    ╘════╧═══════════╧═════════╛

That was easy! How about CLI Helper's vertical table layout?

    >>> print("\n".join(formatter.format_output(iter(data), headers, format_name='vertical')))
    ***************************[ 1. row ]***************************
    id      | 1
    city    | Asgard
    visited | True
    ***************************[ 2. row ]***************************
    id      | 2
    city    | Camelot
    visited | False
    ***************************[ 3. row ]***************************
    id      | 3
    city    | El Dorado
    visited | True


Default Format
++++++++++++++

When you create a :class:`~cli_helpers.tabular_output.TabularOutputFormatter`
object, you can specify a default formatter so you don't have to pass the
format name each time you want to format your data::

    >>> formatter = TabularOutputFormatter(format_name='plain')
    >>> print("\n".join(formatter.format_output(iter(data), headers)))
    id  city       visited
     1  Asgard     True
     2  Camelot    False
     3  El Dorado  True

.. TIP::
   You can get or set the default format whenever you'd like through
   :data:`TabularOutputFormatter.format_name <cli_helpers.tabular_output.TabularOutputFormatter.format_name>`.


Passing Options to the Formatters
+++++++++++++++++++++++++++++++++

Many of the formatters have settings that can be tweaked by passing
an optional argument when you format your data. For example,
if we wanted to enable or disable number parsing on any of
`tabulate's <https://bitbucket.org/astanin/python-tabulate>`_
formats, we could::

    >>> data = [[1, 1.5], [2, 19.605], [3, 100.0]]
    >>> headers = ['id', 'rating']
    >>> print("\n".join(tabular_output.format_output(iter(data), headers, format_name='simple', disable_numparse=True)))
    id  rating
    --  ------
    1   1.5
    2   19.605
    3   100.0
    >>> print("\n".join(tabular_output.format_output(iter(data), headers, format_name='simple', disable_numparse=False)))
    id   rating
    --  -------
     1    1.5
     2   19.605
     3  100


Lists and tuples and bytearrays. Oh my!
+++++++++++++++++++++++++++++++++++++++

:mod:`~cli_helpers.tabular_output` supports any :term:`iterable`, not just
a :class:`list` or :class:`tuple`. You can use a :class:`range`,
:func:`enumerate`, a :class:`str`, or even a :class:`bytearray`! Here is a
far-fetched example to prove the point::

    >>> step = 3
    >>> data = [range(n, n + step) for n in range(0, 9, step)]
    >>> headers = 'abc'
    >>> print("\n".join(tabular_output.format_output(iter(data), headers, format_name='simple')))
    a  b  c
    -  -  -
    0  1  2
    3  4  5
    6  7  8

Real life examples include a PyMySQL
:class:`Cursor <pymysql:pymysql.cursors.Cursor>` with
database results or
NumPy :class:`ndarray <numpy:numpy.ndarray>` with data points.
