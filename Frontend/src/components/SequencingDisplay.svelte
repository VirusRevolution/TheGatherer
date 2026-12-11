<script>
    let { sequencing } = $props();
</script>

<style>
    .notes{
        max-width: 50vw;
        text-align: justify;
    }
    thead th, td {
        padding-right: 40px;
    }
</style>

<section class="sequencing">
    <h1>Sequencing</h1>
    <table>
        <thead>
            <tr>
                <th colspan="2">Preparation</th>
                <th colspan="2">Strategy</th>
                <th>Notes</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <th>Extraction Method</th>
                <td>{sequencing.preparation.extraction_method}</td>
                <th>Sequencer</th>
                <td>{sequencing.strategy.sequencer}</td>
                <td class="notes" rowspan="5">{sequencing.strategy.notes}</td>
            </tr>
            <tr>
                <th>Library Preparation</th>
                <td>{sequencing.preparation.library_preparation}</td>
                <th>R1</th>
                <td>{sequencing.strategy.r1}</td>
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
</section>