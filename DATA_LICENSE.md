# Public data attribution

I-Cheng Yeh and Che-hui Lien, *Default of Credit Card Clients*, UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C55S3H

Dataset page: https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients

UCI states the dataset is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**: https://creativecommons.org/licenses/by/4.0/

The public XLS was read using its second header row, the target renamed `default_next_month`, and all 30,000 rows exported to a deterministic compressed CSV. No public rows were removed or outcomes changed. Original/derived checksums and download date are in `data/manifest.json`. Redistribution of the snapshot and derived predictions must retain attribution and indicate these transformations. Credit amounts in the source are NT dollars.

Synthetic annual applicants and fraud-review cases are generated separately by this repository. They are fictional, not a currency conversion, observed UK customers, Zable client records or evidence of real pricing/default outcomes. Charts, reports and numerical outputs must retain the distinction between public and synthetic tracks.
