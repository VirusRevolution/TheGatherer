<script>
    import Overlay from './Overlay.svelte';
    import SequencingSampleForm, { fields } from './SequencingSampleForm.svelte';
    let { sequencing } = $props();
    let samples = $derived(sequencing.samples);
    let showForm = $state(false);
    let saving = $state(false);

    function overlayClosed() {
        if (!saving) showForm = false;
    }

    function sampleSaved(sample) {
        samples = [...samples, sample];
        showForm = false;
    }
</script>

<style>
    .notes{
        max-width: 50vw;
        text-align: justify;
    }
    tr:nth-child(n+2) th {
        text-align: right;
    }
    td {
        text-align: left;
        padding-right: 20px;
    }
    table {
      border-spacing: 10px 0;
    }

</style>

<section class="sequencing">
    <h1>Sequencing</h1>
    <table>
        <thead>
            <tr>
                <th colspan="2">Preparation</th>
                <th colspan="3">Strategy</th>

            </tr>
        </thead>
        <tbody>
            <tr>
                <th>Extraction Method</th>
                <td>{sequencing.preparation.extraction_method}</td>
                <th>Sequencer</th>
                <td>{sequencing.strategy.sequencer}</td>
                <th>Notes</th>
            </tr>
            <tr>
                <th>Library Preparation</th>
                <td>{sequencing.preparation.library_preparation}</td>
                <th>R1</th>
                <td>{sequencing.strategy.r1}</td>
                <td class="notes" rowspan="5">{sequencing.strategy.notes}</td>
            </tr>
            <tr>
                <td colspan="2"></td>
                <th>R2</th>
                <td>{sequencing.strategy.r2}</td>
            </tr>
            <tr>
                <td colspan="2"></td>
                <th>I1</th>
                <td>{sequencing.strategy.i1}</td>
            </tr>
            <tr>
                <td colspan="2"></td>
                <th>I2</th>
                <td>{sequencing.strategy.i2}</td>
            </tr>
        </tbody>
    </table>
    <button onclick={() => showForm = true}>Add sample</button>
    {#if showForm}
        <Overlay {overlayClosed}>
            <SequencingSampleForm experimentId={sequencing.experiment} onSave={sampleSaved} bind:saving />
        </Overlay>
    {/if}
    <div style="overflow-x: auto">
        <table>
            <caption>Sequencing samples</caption>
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
</section>