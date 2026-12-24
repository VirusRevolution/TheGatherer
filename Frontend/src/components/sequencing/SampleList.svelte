<script>
    import Form, { fields } from './SampleForm.svelte';
    import FileForm from '../FileForm.svelte';
    import FileList from '../FileList.svelte';
    import Overlay  from '../Overlay.svelte';

    import { get }          from '../../lib/api.svelte';


    let { sequencing, canEdit } = $props();

    let showForm = $state(false);
    let editSample = $state(null);
    let uploadSample = $state(null);

    let samples = $state([]);
    let saving = $state(false);

    async function loadSamples(){
        const resp = await get(`sequencing/${sequencing.experiment}/samples`);
        if (resp.ok) samples = await resp.json();
    }

	function overlayClosed() {
        if (!saving) {
            showForm = false;
            editSample = null;
        }
    }

    function sampleSaved(sample) {
        if (editSample) samples = samples.map(entry => entry.id === sample.id ? sample : entry);
        else samples = [...samples, sample];
        showForm = false;
        editSample = null;
    }

    function onUpload(changedSample, complete) {
        const sample = samples.find(sample => sample.id === changedSample.id && sample.experiment_id === changedSample.experiment_id);
        if (sample) sample.files = changedSample.files;
        if (complete && uploadSample === sample) uploadSample = null;
    }

    $effect(loadSamples);
</script>

<h2>Samples</h2>
<button onclick={() => showForm = true}>Add sample</button>

<!-- svelte-ignore a11y_no_noninteractive_tabindex (Allow keyboard users to scroll the table.) -->
<div class="sample-table" role="region" aria-label="Sequencing samples" tabindex="0">
    <table>
        <thead>
			<tr>
				{#each fields as [key, label] (key)}
				<th scope="col">{label}</th>
				{/each}
                <th scope="col">Files</th>
			</tr>
        </thead>
        <tbody>
            {#each samples as sample (sample.id)}
            <tr>
                {#each fields as [key] (key)}
                <td>{sample[key] ?? '—'}</td>
                {/each}
                <td><button onclick={() => uploadSample = sample}>Add file(s)</button>
                    {#if canEdit}<button onclick={() => editSample = sample}>Edit Sample</button>{/if}
                </td>
            </tr>
            {#if sample.files.length}
            <tr>
                <td colspan={fields.length + 1}><FileList file_ids={sample.files} /></td>
            </tr>
            {/if}
            {/each}
        </tbody>
    </table>
</div>

{#if showForm || editSample}
<Overlay {overlayClosed} fixed={!!editSample}>
    <Form experimentId={sequencing.experiment} sample={editSample} onSave={sampleSaved} bind:saving />
</Overlay>
{/if}

{#if uploadSample}
<Overlay overlayClosed={() => uploadSample = null}>
    <FileForm caption="Add file to sample {uploadSample.id}" target="sequencing/{encodeURIComponent(uploadSample.experiment_id)}/samples/{encodeURIComponent(uploadSample.id)}/files" {onUpload} />
</Overlay>
{/if}

<!--
<pre>
    <code>
{JSON.stringify(sequencing, null, 2)}
    </code>
</pre>
<!-- -->

<style>
    .sample-table {
        overflow-x: auto;
        margin-top: 1rem;
    }
    table {
        border-collapse: collapse;
    }
    th, td {
        border: 1px solid #999;
        padding: .5rem 1rem;
        text-align: left;
    }
</style>
