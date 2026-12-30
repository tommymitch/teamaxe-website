# teamaxe-website

Tom Mitchell's personal website, https://www.teamaxe.co.uk

A single static page. Project names and pictures, and the five newest papers, come from the
[mica lab website](https://github.com/MicaLaboratory/micalab-website). Pictures and PDFs are
loaded from micalab.org, so nothing is duplicated here.

## Editing

- `template.html`: the page text. **Don't edit `index.html`**, as it is generated.
- `build.py`: the lists of projects and software, with their short descriptions.
- `css/site.css`: the styles. `icons/`: the software icons.

Then rebuild:

    python3 build.py

This needs the lab website in a folder called `micalab-website` next to this one. Run it again
when a project picture or paper changes on the lab site.

## Deploying

Run `./deploy.sh` in the Terminal app. It rebuilds the page, lists what would change on the
server and asks before doing anything. It deletes server files that aren't in this repo.
`./deploy.sh --dry-run` only shows the list.

`.htaccess` sends old `/publications/...` links to the same path on micalab.org, and
everything else to https://www.teamaxe.co.uk.
