// The whole file is inert outside /explore: the asset registry serves it on
// every page, so each entry point checks for the search form first.
function on_explore_page() {
    return document.getElementById('filters') !== null;
}

document.addEventListener('DOMContentLoaded', () => {
    if (!on_explore_page()) return;
    send_query();
});

function send_query() {

    console.log("send query...")

    document.getElementById('results').innerHTML = '';
    document.getElementById("results_not_found").style.display = "none";
    console.log("hide not found icon");

    const filters = document.querySelectorAll('#filters input, #filters select, #filters [type="radio"]');

    // Sequencing guard: each new query supersedes the previous one, so the
    // in-flight request is aborted before a new one starts. Only the latest
    // response can repaint the result list.
    let inFlightController = null;

    filters.forEach(filter => {
        // Selects and radios do not fire "input" on every browser (Chrome only
        // fires "change" for a programmatic option click), so both events run
        // the search. When a control fires both, the abort guard collapses
        // them into a single repaint.
        ['input', 'change'].forEach(eventType => filter.addEventListener(eventType, () => {
            const csrfToken = document.getElementById('csrf_token').value;

            const typeFilters = {};
            document.querySelectorAll('[data-explore-filter]').forEach(input => {
                const value = input.value.trim();
                if (value !== '') {
                    typeFilters[input.dataset.exploreFilter] = value;
                }
            });

            const searchCriteria = {
                csrf_token: csrfToken,
                query: document.querySelector('#query').value,
                author: document.querySelector('#author').value,
                start_date: document.querySelector('#start_date').value,
                end_date: document.querySelector('#end_date').value,
                tags: document.querySelector('#tags').value
                    .split(',')
                    .map(tag => tag.trim())
                    .filter(tag => tag !== ''),
                publication_type: document.querySelector('#publication_type').value,
                dataset_type: document.querySelector('#dataset_type').value,
                sorting: document.querySelector('[name="sorting"]:checked').value,
                ...typeFilters,
            };

            sync_url(searchCriteria);

            console.log(document.querySelector('#publication_type').value);

            if (inFlightController !== null) {
                inFlightController.abort();
            }
            inFlightController = new AbortController();

            fetch('/explore', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(searchCriteria),
                signal: inFlightController.signal,
            })
                .then(response => response.json())
                .then(data => {

                    console.log(data);
                    document.getElementById('results').innerHTML = '';

                    // results counter
                    const resultCount = data.length;
                    const resultText = resultCount === 1 ? 'dataset' : 'datasets';
                    document.getElementById('results_number').textContent = `${resultCount} ${resultText} found`;

                    if (resultCount === 0) {
                        console.log("show not found icon");
                        document.getElementById("results_not_found").style.display = "block";
                    } else {
                        document.getElementById("results_not_found").style.display = "none";
                    }


                    data.forEach(dataset => {
                        let card = document.createElement('div');
                        card.className = 'col-12';
                        card.innerHTML = `
                            <div class="card">
                                <div class="card-body">
                                    <div class="d-flex align-items-center justify-content-between">
                                        <h3><a href="${dataset.url}">${dataset.title}</a></h3>
                                        <div>
                                            <span class="badge bg-info text-dark me-1">${dataset.type.toUpperCase()}</span>
                                            <span class="badge bg-primary" style="cursor: pointer;" onclick="set_publication_type_as_query('${dataset.publication_type}')">${dataset.publication_type}</span>
                                        </div>
                                    </div>
                                    <p class="text-secondary">${formatDate(dataset.created_at)}</p>

                                    <div class="row mb-2">

                                        <div class="col-md-4 col-12">
                                            <span class=" text-secondary">
                                                Description
                                            </span>
                                        </div>
                                        <div class="col-md-8 col-12">
                                            <p class="card-text">${dataset.description}</p>
                                        </div>

                                    </div>

                                    <div class="row mb-2">

                                        <div class="col-md-4 col-12">
                                            <span class=" text-secondary">
                                                Authors
                                            </span>
                                        </div>
                                        <div class="col-md-8 col-12">
                                            ${dataset.authors.map(author => `
                                                <p class="p-0 m-0">${author.name}${author.affiliation ? ` (${author.affiliation})` : ''}${author.orcid ? ` (${author.orcid})` : ''}</p>
                                            `).join('')}
                                        </div>

                                    </div>

                                    <div class="row mb-2">

                                        <div class="col-md-4 col-12">
                                            <span class=" text-secondary">
                                                Tags
                                            </span>
                                        </div>
                                        <div class="col-md-8 col-12">
                                            ${dataset.tags.map(tag => `<span class="badge bg-primary me-1" style="cursor: pointer;" onclick="set_tag_as_query('${tag}')">${tag}</span>`).join('')}
                                        </div>

                                    </div>

                                    <div class="row mb-2">

                                        <div class="col-md-4 col-12">
                                            <span class=" text-secondary">
                                                Activity
                                            </span>
                                        </div>
                                        <div class="col-md-8 col-12">
                                            <p class="p-0 m-0" title="Unique per user or anonymous visitor, browser and dataset: repeated clicks are not counted.">
                                                ${dataset.counts.views} views &middot; ${dataset.counts.downloads} downloads (unique browsers)
                                            </p>
                                        </div>

                                    </div>

                                    <div class="row">

                                        <div class="col-md-4 col-12">

                                        </div>
                                        <div class="col-md-8 col-12">
                                            <a href="${dataset.url}" class="btn btn-outline-primary btn-sm" id="search" style="border-radius: 5px;">
                                                View dataset
                                            </a>
                                            <a href="/dataset/download/${dataset.id}" class="btn btn-outline-primary btn-sm" id="search" style="border-radius: 5px;">
                                                Download (${dataset.total_size_in_human_format})
                                            </a>
                                        </div>


                                    </div>

                                </div>
                            </div>
                        `;

                        document.getElementById('results').appendChild(card);
                    });
                    renderActiveFilters();
                })
                .catch(error => {
                    // Aborted requests are superseded queries, not failures.
                    if (error.name !== 'AbortError') {
                        throw error;
                    }
                });
        }));
    });
}

function sync_url(searchCriteria) {
    const params = new URLSearchParams();
    if (searchCriteria.query) params.set('query', searchCriteria.query);
    if (searchCriteria.author) params.set('author', searchCriteria.author);
    if (searchCriteria.start_date) params.set('start_date', searchCriteria.start_date);
    if (searchCriteria.end_date) params.set('end_date', searchCriteria.end_date);
    if (searchCriteria.tags && searchCriteria.tags.length > 0) {
        params.set('tags', searchCriteria.tags.join(','));
    }
    if (searchCriteria.publication_type && searchCriteria.publication_type !== 'any') {
        params.set('publication_type', searchCriteria.publication_type);
    }
    if (searchCriteria.dataset_type && searchCriteria.dataset_type !== 'any') {
        params.set('dataset_type', searchCriteria.dataset_type);
    }
    if (searchCriteria.sorting && searchCriteria.sorting !== 'newest') {
        params.set('sorting', searchCriteria.sorting);
    }
    const known = new Set([
        'csrf_token', 'query', 'author', 'start_date', 'end_date', 'tags',
        'publication_type', 'dataset_type', 'sorting',
    ]);
    Object.entries(searchCriteria).forEach(([key, value]) => {
        if (!known.has(key) && value !== '' && value !== null && value !== undefined) {
            params.set(key, value);
        }
    });
    const queryString = params.toString();
    window.history.replaceState({}, '', queryString ? `/explore?${queryString}` : '/explore');
}

function renderActiveFilters() {
    const container = document.getElementById('active-filters');
    if (!container) return;

    const entries = [];
    const common = [
        ['#query', 'Search'],
        ['#author', 'Author'],
        ['#start_date', 'From'],
        ['#end_date', 'To'],
        ['#tags', 'Tags'],
        ['#publication_type', 'Publication type'],
        ['#dataset_type', 'Dataset type'],
    ];
    common.forEach(([selector, label]) => {
        const input = document.querySelector(selector);
        if (!input || !input.value.trim()) return;
        if ((selector === '#publication_type' || selector === '#dataset_type') && input.value === 'any') {
            return;
        }
        entries.push({input, label, value: input.value.trim()});
    });
    document.querySelectorAll('[data-explore-filter]').forEach(input => {
        if (!input.value.trim()) return;
        const labelElement = document.querySelector(`label[for="${input.id}"]`);
        entries.push({
            input,
            label: labelElement ? labelElement.textContent.trim() : input.dataset.exploreFilter,
            value: input.value.trim(),
        });
    });

    container.innerHTML = '';
    if (entries.length === 0) {
        const empty = document.createElement('span');
        empty.className = 'text-secondary small';
        empty.textContent = 'No active filters';
        container.appendChild(empty);
        return;
    }

    entries.forEach(entry => {
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'btn btn-sm btn-outline-primary me-1 mb-1';
        chip.title = `Remove ${entry.label}`;
        chip.appendChild(document.createTextNode(`${entry.label}: `));
        const value = document.createElement('strong');
        value.textContent = entry.value;
        chip.appendChild(value);
        chip.appendChild(document.createTextNode(' ×'));
        chip.addEventListener('click', () => {
            if (entry.input.id === 'publication_type' || entry.input.id === 'dataset_type') {
                entry.input.value = 'any';
            } else {
                entry.input.value = '';
            }
            tableRefresh();
        });
        container.appendChild(chip);
    });
}

function tableRefresh() {
    const searchInput = document.querySelector('#query');
    if (searchInput) {
        searchInput.dispatchEvent(new Event('input', {bubbles: true}));
    }
}

function formatDate(dateString) {
    const options = {day: 'numeric', month: 'long', year: 'numeric', hour: 'numeric', minute: 'numeric'};
    const date = new Date(dateString);
    return date.toLocaleString('en-US', options);
}

function set_tag_as_query(tagName) {
    const queryInput = document.getElementById('query');
    queryInput.value = tagName.trim();
    queryInput.dispatchEvent(new Event('input', {bubbles: true}));
}

function set_publication_type_as_query(publicationType) {
    const publicationTypeSelect = document.getElementById('publication_type');
    for (let i = 0; i < publicationTypeSelect.options.length; i++) {
        if (publicationTypeSelect.options[i].text === publicationType.trim()) {
            // Set the value of the select to the value of the matching option
            publicationTypeSelect.value = publicationTypeSelect.options[i].value;
            break;
        }
    }
    publicationTypeSelect.dispatchEvent(new Event('input', {bubbles: true}));
}

// Guarded: the asset registry serves every feature's script on every page, so
// this file also loads where the explore form does not exist.
if (document.getElementById('clear-filters')) {
    document.getElementById('clear-filters').addEventListener('click', clearFilters);
}

function clearFilters() {

    // Reset the search query
    let queryInput = document.querySelector('#query');
    queryInput.value = "";
    // queryInput.dispatchEvent(new Event('input', {bubbles: true}));

    let authorInput = document.querySelector('#author');
    if (authorInput) {
        authorInput.value = "";
    }

    document.querySelector('#start_date').value = "";
    document.querySelector('#end_date').value = "";
    document.querySelector('#tags').value = "";

    // Reset the publication type to its default value
    let publicationTypeSelect = document.querySelector('#publication_type');
    publicationTypeSelect.value = "any"; // replace "any" with whatever your default value is
    document.querySelector('#dataset_type').value = "any";
    document.querySelectorAll('[data-explore-filter]').forEach(input => {
        input.value = '';
    });
    // publicationTypeSelect.dispatchEvent(new Event('input', {bubbles: true}));

    // Reset the sorting option
    let sortingOptions = document.querySelectorAll('[name="sorting"]');
    sortingOptions.forEach(option => {
        option.checked = option.value == "newest"; // replace "default" with whatever your default value is
        // option.dispatchEvent(new Event('input', {bubbles: true}));
    });

    // Perform a new search with the reset filters
    queryInput.dispatchEvent(new Event('input', {bubbles: true}));
}

document.addEventListener('DOMContentLoaded', () => {

    if (!on_explore_page()) return;

    const urlParams = new URLSearchParams(window.location.search);
    const queryParam = urlParams.get('query');
    const authorParam = urlParams.get('author');
    const startDateParam = urlParams.get('start_date');
    const endDateParam = urlParams.get('end_date');
    const tagsParam = urlParams.get('tags');
    const publicationTypeParam = urlParams.get('publication_type');
    const datasetTypeParam = urlParams.get('dataset_type');
    const sortingParam = urlParams.get('sorting');

    if (queryParam && queryParam.trim() !== '') {
        document.getElementById('query').value = queryParam;
    }
    if (authorParam && authorParam.trim() !== '') {
        document.getElementById('author').value = authorParam;
    }
    if (startDateParam) {
        document.getElementById('start_date').value = startDateParam;
    }
    if (endDateParam) {
        document.getElementById('end_date').value = endDateParam;
    }
    if (tagsParam) {
        document.getElementById('tags').value = tagsParam;
    }
    if (publicationTypeParam) {
        document.getElementById('publication_type').value = publicationTypeParam;
    }
    if (datasetTypeParam) {
        document.getElementById('dataset_type').value = datasetTypeParam;
    }
    document.querySelectorAll('[data-explore-filter]').forEach(input => {
        const value = urlParams.get(input.dataset.exploreFilter);
        if (value !== null) {
            input.value = value;
        }
    });
    if (sortingParam === 'oldest') {
        document.querySelector('[name="sorting"][value="oldest"]').checked = true;
        document.querySelector('[name="sorting"][value="newest"]').checked = false;
    }

    document.getElementById('query').dispatchEvent(new Event('input', {bubbles: true}));
});