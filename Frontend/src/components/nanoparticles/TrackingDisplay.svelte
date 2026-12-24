<script>
    import Samples from './SampleList.svelte';
    import { setup_fields } from './fields.svelte';
    let { npt, canEdit } = $props();

    const tableFields = setup_fields.filter(field => field !== 'description' && field !== 'notes');
    const pairs = [];

    for (let i = 0; i < tableFields.length; i += 2) {
        pairs.push(tableFields.slice(i, i + 2));
    }
</script>

<style>
    tbody th{
        text-align: right;
    }
</style>

<section class="sequencing">
    <h1>Nanoparticle Tracking</h1>
    {#if npt.description}
        <p>{npt.description}</p>
    {/if}
    <table>
        <thead>
            <tr>
                <th colspan="4">Experiment Setup</th>
            </tr>
        </thead>
        <tbody>
        {#each pairs as pair, i (i)}
            <tr>
                {#each pair as field (field)}
                    <th>{field.replace('_', ' ')}</th>
                    <td>{npt[field]}</td>
                {/each}
            </tr>
        {/each}
        </tbody>
    </table>
    {#if npt.notes}
        <p>{npt.notes}</p>
    {/if}

    <Samples {npt} {canEdit} />
</section>

