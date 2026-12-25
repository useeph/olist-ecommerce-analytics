# Power BI dashboard - build instructions

No `.pbix` is committed (binary, and it was not built in this environment). This folder is
the spec to build it in Power BI Desktop (Windows, free):

- [`data_model.md`](data_model.md) - tables, keys, relationships (CSV option and PostgreSQL star schema)
- [`dax_measures.md`](dax_measures.md) - all DAX measures (KPI cards, trend, cohort matrix, RFM, delivery)
- [`page_layout.md`](page_layout.md) - four report pages, visual-by-visual

Static previews of the main visuals, rendered with matplotlib from the real query results,
are in [`../reports/figures/`](../reports/figures/).

## Step-by-step

1. **Produce the data.** From the repo root run `make all` (or `./run_all.sh`). This starts
   Postgres, loads the data and writes the CSVs to `outputs/`. Keep the container running if
   you use Option B.
2. **Open Power BI Desktop -> Get Data.**
   - Option A: *Text/CSV* -> load every file in `outputs/` (use *Folder* to grab them at once,
     then split into separate queries).
   - Option B: *PostgreSQL database* -> server `localhost:55433`, database `olist`, Import mode
     -> select the views/tables listed in `data_model.md`.
     (If prompted for an Npgsql provider, recent Power BI versions ship it built-in; otherwise
     install Npgsql per Microsoft's docs.)
3. **Power Query clean-up.** Set data types (dates, fixed decimal for money). For Option B add
   `OrderDate`, `DaysLate`, `IsLate`, `Delivery Bucket` columns. Close & Apply.
4. **Create `DimDate`** with the DAX in `dax_measures.md`, mark it as the date table, build the
   Year > Quarter > Month > Date hierarchy.
5. **Model view.** Create the relationships in `data_model.md` (single direction, many-to-one).
   Hide key columns.
6. **Measures.** Create the `_Measures` table and paste the measures from `dax_measures.md`.
   Set formats: currency `R$ #,0`, percentages `0.0%`, review score `0.00`.
7. **Pages.** Build the four pages in `page_layout.md`. Add the slicer row and sync it
   (View -> Sync slicers).
8. **Sanity-check numbers** against the CSVs: e.g. the Total Revenue card with no filters must
   equal `outputs/kpi_summary.csv -> total_revenue`, and the cohort matrix must match
   `outputs/cohort_retention.csv`.
9. **Save** as `powerbi/olist_dashboard.pbix` (gitignored by default - remove `*.pbix` from
   `.gitignore` if you want to commit it) and export page screenshots to
   `reports/figures/powerbi_*.png` for the README.
