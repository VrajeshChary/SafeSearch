# SafeShare on Vercel

The production web edition is available at https://safeshare-ecru.vercel.app. Its source is in web/. The site serves static HTML, CSS, JavaScript and a fictional sample CSV. Upload, detection, selection, masking and download run in the browser. The sample button fetches the bundled sample from the same site.

From web/ run `vercel deploy --prod --yes --scope vrajeshcharys-projects --project safeshare` using the authenticated project account. Keep local credentials and Vercel link metadata out of source control.

The web edition uses a separate JavaScript implementation. The native Streamlit release and its checksum-verified archive remain the previously tested Windows workflow. The hosted edition has its own browser verification covering the sample, category review, malformed input, UTF-16 redaction, download contents and request behavior.

