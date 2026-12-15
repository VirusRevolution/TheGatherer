<script>
    import Overlay from './Overlay.svelte';
    import SequencingSampleForm, { fields } from './SequencingSampleForm.svelte';
    import { get } from '../lib/api.svelte';

    let { sequencing } = $props();

    let showForm = $state(false);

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
			</tr>
        </thead>
        <tbody>
            {#each samples as sample (sample.id)}
            <tr>
                {#each fields as [key] (key)}
                <td>{sample[key] ?? '—'}</td>
                {/each}
            </tr>
            {/each}
        </tbody>
    </table>
</div>

{#if showForm}
<Overlay {overlayClosed}>
    <SequencingSampleForm experimentId={sequencing.experiment} onSave={sampleSaved} bind:saving />
</Overlay>
{/if}

<!--
<pre>
    <code>
{JSON.stringify(sequencing, null, 2)}
    </code>
</pre>
<!-- -->