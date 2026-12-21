<script>
    import FileForm from './FileForm.svelte';
    import FileList from './FileList.svelte';
    import Overlay from './Overlay.svelte';
    import SequencingSampleForm, { fields } from './SequencingSampleForm.svelte';
    import { get } from '../lib/api.svelte';

    let { sequencing } = $props();

    let showForm = $state(false);
    let uploadSample = $state(null);

    let samples = $state([]);
    let saving = $state(false);

    async function loadSamples(){
        const resp = await get(`sequencing/samples/${sequencing.experiment}`);
        if (resp.ok) samples = await resp.json();
    }

	function overlayClosed() {
        if (!saving) showForm = false;
    }

    function sampleSaved(sample) {
        samples = [...samples, sample];
        showForm = false;
    }

    function onUpload(changedSample, complete) {
        const sample = samples.find(sample => sample.id === changedSample.id && sample.experiment === changedSample.experiment);
        if (sample) sample.files = changedSample.files;
        if (complete && uploadSample === sample) uploadSample = null;
    }

    $effect(loadSamples);
</script>

<h2>Samples</h2>
<button onclick={() => showForm = true}>Add sample</button>

<div style="overflow-x: auto">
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
                <td><button onclick={() => uploadSample = sample}>Add file(s)</button></td>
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

{#if showForm}
<Overlay {overlayClosed}>
    <SequencingSampleForm experimentId={sequencing.experiment} onSave={sampleSaved} bind:saving />
</Overlay>
{/if}

{#if uploadSample}
<Overlay overlayClosed={() => uploadSample = null}>
    <FileForm caption="Add file to sample {uploadSample.id}"
              target="sequencing/samples/{encodeURIComponent(uploadSample.experiment)}/files?sample_id={encodeURIComponent(uploadSample.id)}" {onUpload} />
</Overlay>
{/if}

<!--
<pre>
    <code>
{JSON.stringify(sequencing, null, 2)}
    </code>
</pre>
<!-- -->